"""
Item resource endpoints.

Provides CRUD operations for item resources with caching support.
"""

from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity
from http import HTTPStatus

from app import db
from app.api.v1 import api_v1_bp
from app.models.item import Item
from app.services.cache_service import CacheService
from app.utils.responses import success_response, error_response, paginated_response


@api_v1_bp.route("/items", methods=["GET"])
@jwt_required()
def get_items():
    """
    Get paginated list of items.

    Query parameters:
        page: Page number (default: 1)
        per_page: Items per page (default: 10)

    Returns:
        JSON response with paginated items
    """
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    # Validate pagination parameters
    if page < 1 or per_page < 1 or per_page > 100:
        return error_response(
            message="Invalid pagination parameters",
            status_code=HTTPStatus.BAD_REQUEST
        )

    current_user_id = get_jwt_identity()

    # Try cache first
    cache_service = CacheService()
    cache_key = f"items:user:{current_user_id}:page:{page}:per_page:{per_page}"
    cached_result = cache_service.get(cache_key)

    if cached_result:
        return paginated_response(**cached_result)

    # Query database
    pagination = Item.query.filter_by(user_id=current_user_id).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    items_data = [item.to_dict() for item in pagination.items]

    result = {
        "items": items_data,
        "page": page,
        "per_page": per_page,
        "total": pagination.total
    }

    # Cache the result
    cache_service.set(cache_key, result, ttl=60)

    return paginated_response(**result)


@api_v1_bp.route("/items/<int:item_id>", methods=["GET"])
@jwt_required()
def get_item(item_id: int):
    """
    Get a specific item by ID.

    Args:
        item_id: Item ID

    Returns:
        JSON response with item data
    """
    current_user_id = get_jwt_identity()

    # Try cache first
    cache_service = CacheService()
    cached_item = cache_service.get(f"item:{item_id}")

    if cached_item:
        # Verify ownership
        if cached_item.get("user_id") != current_user_id:
            return error_response(
                message="Access denied",
                status_code=HTTPStatus.FORBIDDEN
            )
        return success_response(data=cached_item)

    # Query database
    item = Item.query.get(item_id)

    if not item:
        return error_response(
            message="Item not found",
            status_code=HTTPStatus.NOT_FOUND
        )

    if item.user_id != current_user_id:
        return error_response(
            message="Access denied",
            status_code=HTTPStatus.FORBIDDEN
        )

    item_data = item.to_dict()

    # Cache the result
    cache_service.set(f"item:{item_id}", item_data, ttl=300)

    return success_response(data=item_data)


@api_v1_bp.route("/items", methods=["POST"])
@jwt_required()
def create_item():
    """
    Create a new item.

    Expected JSON payload:
        {
            "name": "Item name",
            "description": "Item description",
            "price": 99.99
        }

    Returns:
        JSON response with created item
    """
    current_user_id = get_jwt_identity()
    data = request.get_json()

    if not data or not data.get("name"):
        return error_response(
            message="Name is required",
            status_code=HTTPStatus.BAD_REQUEST
        )

    item = Item(
        name=data["name"],
        description=data.get("description"),
        price=data.get("price", 0.0),
        user_id=current_user_id
    )

    db.session.add(item)
    db.session.commit()

    # Invalidate list cache
    cache_service = CacheService()
    cache_service.delete_pattern(f"items:user:{current_user_id}:*")

    return success_response(
        data=item.to_dict(),
        message="Item created successfully",
        status_code=HTTPStatus.CREATED
    )


@api_v1_bp.route("/items/<int:item_id>", methods=["PUT"])
@jwt_required()
def update_item(item_id: int):
    """
    Update an existing item.

    Args:
        item_id: Item ID

    Expected JSON payload:
        {
            "name": "Updated name",
            "description": "Updated description",
            "price": 149.99
        }

    Returns:
        JSON response with updated item
    """
    current_user_id = get_jwt_identity()
    item = Item.query.get(item_id)

    if not item:
        return error_response(
            message="Item not found",
            status_code=HTTPStatus.NOT_FOUND
        )

    if item.user_id != current_user_id:
        return error_response(
            message="Access denied",
            status_code=HTTPStatus.FORBIDDEN
        )

    data = request.get_json()

    if "name" in data:
        item.name = data["name"]
    if "description" in data:
        item.description = data["description"]
    if "price" in data:
        item.price = data["price"]

    db.session.commit()

    # Invalidate caches
    cache_service = CacheService()
    cache_service.delete(f"item:{item_id}")
    cache_service.delete_pattern(f"items:user:{current_user_id}:*")

    return success_response(
        data=item.to_dict(),
        message="Item updated successfully"
    )


@api_v1_bp.route("/items/<int:item_id>", methods=["DELETE"])
@jwt_required()
def delete_item(item_id: int):
    """
    Delete an item.

    Args:
        item_id: Item ID

    Returns:
        JSON response confirming deletion
    """
    current_user_id = get_jwt_identity()
    item = Item.query.get(item_id)

    if not item:
        return error_response(
            message="Item not found",
            status_code=HTTPStatus.NOT_FOUND
        )

    if item.user_id != current_user_id:
        return error_response(
            message="Access denied",
            status_code=HTTPStatus.FORBIDDEN
        )

    db.session.delete(item)
    db.session.commit()

    # Invalidate caches
    cache_service = CacheService()
    cache_service.delete(f"item:{item_id}")
    cache_service.delete_pattern(f"items:user:{current_user_id}:*")

    return success_response(
        message="Item deleted successfully",
        status_code=HTTPStatus.NO_CONTENT
    )
