"""Flask application factory for the Boston Housing Price Prediction app."""

import logging
import time
from typing import Any

from flask import Flask, g, jsonify, request
from werkzeug.exceptions import HTTPException

from app.models.model_loader import ModelArtifacts, load_artifacts
from app.routes import main_bp, prediction_bp
from app.schemas.prediction_schema import error_response_payload
from app.services.prediction_service import PredictionService
from config import get_config


def _configure_logging(app: Flask) -> None:
    """Configure structured logging for application and request tracing."""
    level_name = app.config.get("LOG_LEVEL", "INFO")
    log_level = getattr(logging, level_name, logging.INFO)

    root_logger = logging.getLogger()
    if not root_logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)
    root_logger.setLevel(log_level)
    app.logger.setLevel(log_level)


def _register_request_logging(app: Flask) -> None:
    """Log incoming requests and response timings."""

    @app.before_request
    def _start_timer() -> None:
        g.request_start_time = time.perf_counter()

    @app.after_request
    def _log_request(response):
        elapsed_ms = (time.perf_counter() - getattr(g, "request_start_time", time.perf_counter())) * 1000
        app.logger.info(
            "%s %s -> %s (%.1f ms)",
            request.method,
            request.path,
            response.status_code,
            elapsed_ms,
        )
        return response


def _register_error_handlers(app: Flask) -> None:
    """Register clean JSON error handlers for API routes and safe error responses."""

    @app.errorhandler(413)
    def handle_payload_too_large(_err):
        if request.path.startswith("/api/"):
            return (
                jsonify(
                    error_response_payload(
                        "PAYLOAD_TOO_LARGE",
                        "Request payload exceeds the maximum allowed size.",
                    )
                ),
                413,
            )
        return "Request payload too large.", 413

    @app.errorhandler(404)
    def handle_not_found(err):
        if request.path.startswith("/api/"):
            return (
                jsonify(
                    error_response_payload(
                        "NOT_FOUND",
                        "The requested API endpoint does not exist.",
                    )
                ),
                404,
            )
        return err

    @app.errorhandler(405)
    def handle_method_not_allowed(err):
        if request.path.startswith("/api/"):
            return (
                jsonify(
                    error_response_payload(
                        "METHOD_NOT_ALLOWED",
                        "HTTP method is not allowed for this endpoint.",
                    )
                ),
                405,
            )
        return err

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        if isinstance(err, HTTPException):
            if request.path.startswith("/api/"):
                return (
                    jsonify(
                        error_response_payload(
                            "HTTP_ERROR",
                            err.description or "Request error.",
                        )
                    ),
                    err.code or 500,
                )
            return err

        app.logger.exception("Unhandled server exception: %s", err)
        if request.path.startswith("/api/"):
            return (
                jsonify(
                    error_response_payload(
                        "INTERNAL_ERROR",
                        "An unexpected server error occurred.",
                    )
                ),
                500,
            )
        return "An unexpected server error occurred.", 500


def create_app(
    config_name: str | None = None,
    artifacts: ModelArtifacts | None = None,
    config_overrides: dict[str, Any] | None = None,
) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    config_obj = get_config(config_name)
    app.config.from_object(config_obj)

    if config_overrides:
        app.config.update(config_overrides)

    _configure_logging(app)
    _register_request_logging(app)
    _register_error_handlers(app)

    # Load ML model and scaler once during application startup.
    loaded_artifacts = (
        artifacts
        if artifacts is not None
        else load_artifacts(app.config["MODEL_PATH"], app.config["SCALER_PATH"])
    )
    app.extensions["model_artifacts"] = loaded_artifacts
    app.extensions["prediction_service"] = PredictionService(loaded_artifacts)

    app.register_blueprint(main_bp)
    app.register_blueprint(prediction_bp)

    return app
