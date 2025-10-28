"""
Health check endpoints.

Provides endpoints for monitoring application health and status.
"""

from flask import current_app
from sqlalchemy import text

from app import db
from app.api.v1 import api_v1_bp
from app.utils.responses import success_response, error_response
from http import HTTPStatus


@api_v1_bp.route("/health", methods=["GET"])
def health_check():
    """
    Basic health check endpoint.

    Returns:
        JSON response with application status
    """
    return success_response(
        data={"status": "healthy", "version": "1.0.0"},
        message="Application is running"
    )


@api_v1_bp.route("/health/detailed", methods=["GET"])
def detailed_health_check():
    """
    Detailed health check including database and Redis connectivity.

    Returns:
        JSON response with detailed health information
    """
    health_status = {
        "application": "healthy",
        "database": "unknown",
        "cache": "unknown"
    }

    # Check database connection
    try:
        db.session.execute(text("SELECT 1"))
        health_status["database"] = "healthy"
    except Exception as e:
        current_app.logger.error(f"Database health check failed: {str(e)}")
        health_status["database"] = "unhealthy"

    # Check Redis connection
    try:
        current_app.redis.ping()
        health_status["cache"] = "healthy"
    except Exception as e:
        current_app.logger.error(f"Redis health check failed: {str(e)}")
        health_status["cache"] = "unhealthy"

    # Determine overall status
    overall_healthy = all(
        status == "healthy" for status in health_status.values()
    )

    if overall_healthy:
        return success_response(
            data=health_status,
            message="All systems operational"
        )
    else:
        return error_response(
            message="Some systems are unhealthy",
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            errors=health_status
        )
