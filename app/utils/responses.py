"""
Standard API response utilities.

Provides consistent response formatting across all API endpoints.
"""

from typing import Any, Dict, Optional, Tuple
from flask import jsonify
from http import HTTPStatus


def success_response(
    data: Any = None,
    message: str = "Success",
    status_code: int = HTTPStatus.OK
) -> Tuple[Dict, int]:
    """
    Generate a success response.

    Args:
        data: Response data payload
        message: Success message
        status_code: HTTP status code

    Returns:
        Tuple of (response dict, status code)
    """
    response = {
        "success": True,
        "message": message,
        "data": data
    }
    return jsonify(response), status_code


def error_response(
    message: str = "An error occurred",
    status_code: int = HTTPStatus.BAD_REQUEST,
    errors: Optional[Dict] = None
) -> Tuple[Dict, int]:
    """
    Generate an error response.

    Args:
        message: Error message
        status_code: HTTP status code
        errors: Additional error details

    Returns:
        Tuple of (response dict, status code)
    """
    response = {
        "success": False,
        "message": message
    }

    if errors:
        response["errors"] = errors

    return jsonify(response), status_code


def paginated_response(
    items: list,
    page: int,
    per_page: int,
    total: int,
    message: str = "Success"
) -> Tuple[Dict, int]:
    """
    Generate a paginated response.

    Args:
        items: List of items for current page
        page: Current page number
        per_page: Items per page
        total: Total number of items
        message: Success message

    Returns:
        Tuple of (response dict, status code)
    """
    total_pages = (total + per_page - 1) // per_page

    response = {
        "success": True,
        "message": message,
        "data": items,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
    }
    return jsonify(response), HTTPStatus.OK
