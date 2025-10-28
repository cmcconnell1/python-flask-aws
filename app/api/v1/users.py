"""
User management endpoints.

Provides endpoints for user registration, authentication, and profile management.
"""

from flask import request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity
)
from http import HTTPStatus

from app import db
from app.api.v1 import api_v1_bp
from app.models.user import User
from app.services.cache_service import CacheService
from app.utils.responses import success_response, error_response


@api_v1_bp.route("/auth/register", methods=["POST"])
def register():
    """
    Register a new user.

    Expected JSON payload:
        {
            "email": "user@example.com",
            "password": "password123",
            "username": "username"
        }

    Returns:
        JSON response with user data and tokens
    """
    data = request.get_json()

    if not data or not all(k in data for k in ["email", "password", "username"]):
        return error_response(
            message="Missing required fields",
            status_code=HTTPStatus.BAD_REQUEST
        )

    # Check if user already exists
    if User.query.filter_by(email=data["email"]).first():
        return error_response(
            message="Email already registered",
            status_code=HTTPStatus.CONFLICT
        )

    if User.query.filter_by(username=data["username"]).first():
        return error_response(
            message="Username already taken",
            status_code=HTTPStatus.CONFLICT
        )

    # Create new user
    user = User(
        email=data["email"],
        username=data["username"]
    )
    user.set_password(data["password"])

    db.session.add(user)
    db.session.commit()

    # Generate tokens
    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)

    return success_response(
        data={
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token
        },
        message="User registered successfully",
        status_code=HTTPStatus.CREATED
    )


@api_v1_bp.route("/auth/login", methods=["POST"])
def login():
    """
    Authenticate user and generate tokens.

    Expected JSON payload:
        {
            "email": "user@example.com",
            "password": "password123"
        }

    Returns:
        JSON response with tokens
    """
    data = request.get_json()

    if not data or not all(k in data for k in ["email", "password"]):
        return error_response(
            message="Missing email or password",
            status_code=HTTPStatus.BAD_REQUEST
        )

    user = User.query.filter_by(email=data["email"]).first()

    if not user or not user.check_password(data["password"]):
        return error_response(
            message="Invalid credentials",
            status_code=HTTPStatus.UNAUTHORIZED
        )

    # Generate tokens
    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)

    return success_response(
        data={
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token
        },
        message="Login successful"
    )


@api_v1_bp.route("/auth/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """
    Refresh access token using refresh token.

    Returns:
        JSON response with new access token
    """
    current_user_id = get_jwt_identity()
    access_token = create_access_token(identity=current_user_id)

    return success_response(
        data={"access_token": access_token},
        message="Token refreshed successfully"
    )


@api_v1_bp.route("/users/me", methods=["GET"])
@jwt_required()
def get_current_user():
    """
    Get current user profile.

    Returns:
        JSON response with user data
    """
    current_user_id = get_jwt_identity()

    # Try to get from cache first
    cache_service = CacheService()
    cached_user = cache_service.get(f"user:{current_user_id}")

    if cached_user:
        return success_response(
            data=cached_user,
            message="User profile retrieved"
        )

    # Get from database
    user = User.query.get(current_user_id)

    if not user:
        return error_response(
            message="User not found",
            status_code=HTTPStatus.NOT_FOUND
        )

    user_data = user.to_dict()

    # Cache the result
    cache_service.set(f"user:{current_user_id}", user_data, ttl=300)

    return success_response(
        data=user_data,
        message="User profile retrieved"
    )


@api_v1_bp.route("/users/me", methods=["PUT"])
@jwt_required()
def update_current_user():
    """
    Update current user profile.

    Expected JSON payload:
        {
            "username": "new_username"
        }

    Returns:
        JSON response with updated user data
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return error_response(
            message="User not found",
            status_code=HTTPStatus.NOT_FOUND
        )

    data = request.get_json()

    if "username" in data:
        # Check if username is already taken
        existing_user = User.query.filter_by(username=data["username"]).first()
        if existing_user and existing_user.id != user.id:
            return error_response(
                message="Username already taken",
                status_code=HTTPStatus.CONFLICT
            )
        user.username = data["username"]

    db.session.commit()

    # Invalidate cache
    cache_service = CacheService()
    cache_service.delete(f"user:{current_user_id}")

    return success_response(
        data=user.to_dict(),
        message="User profile updated successfully"
    )
