"""
Global error handlers for the application.
"""

from flask import Flask
from flask_jwt_extended.exceptions import JWTExtendedException
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from http import HTTPStatus

from app.utils.responses import error_response


def register_error_handlers(app: Flask) -> None:
    """
    Register global error handlers.

    Args:
        app: Flask application instance
    """

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        """Handle HTTP exceptions."""
        return error_response(
            message=error.description or "HTTP error occurred",
            status_code=error.code or HTTPStatus.INTERNAL_SERVER_ERROR
        )

    @app.errorhandler(JWTExtendedException)
    def handle_jwt_exception(error: JWTExtendedException):
        """Handle JWT exceptions."""
        return error_response(
            message=str(error),
            status_code=HTTPStatus.UNAUTHORIZED
        )

    @app.errorhandler(SQLAlchemyError)
    def handle_db_exception(error: SQLAlchemyError):
        """Handle database exceptions."""
        app.logger.error(f"Database error: {str(error)}")
        return error_response(
            message="A database error occurred",
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR
        )

    @app.errorhandler(ValueError)
    def handle_value_error(error: ValueError):
        """Handle value errors."""
        return error_response(
            message=str(error),
            status_code=HTTPStatus.BAD_REQUEST
        )

    @app.errorhandler(Exception)
    def handle_generic_exception(error: Exception):
        """Handle uncaught exceptions."""
        app.logger.error(f"Unhandled exception: {str(error)}", exc_info=True)
        return error_response(
            message="An unexpected error occurred",
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR
        )
