"""Flask application factory, logging setup, security headers, and error handlers."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request
from werkzeug.exceptions import RequestEntityTooLarge

from app.config import get_config
from app.routes.main_routes import main_bp
from app.routes.prediction_routes import prediction_bp
from app.services.model_service import ModelService
from app.services.prediction_service import PredictionService
from app.utils.image_preprocessor import ImagePreprocessor


def _configure_logging(app: Flask) -> None:
    """Configure structured console and rotating file logging."""
    log_level_name = app.config.get("LOG_LEVEL", "INFO")
    log_level = getattr(logging, log_level_name, logging.INFO)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Avoid duplicating handlers if create_app is called multiple times (e.g. tests)
    if not any(
        isinstance(h, logging.StreamHandler) and not isinstance(h, RotatingFileHandler)
        for h in root_logger.handlers
    ):
        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(log_level)
        stream_handler.setFormatter(formatter)
        root_logger.addHandler(stream_handler)

    if not app.config.get("TESTING", False):
        log_dir = Path(app.config["LOG_DIR"])
        try:
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = log_dir / "app.log"
            if not any(
                isinstance(h, RotatingFileHandler)
                and Path(getattr(h, "baseFilename", "")) == log_file
                for h in root_logger.handlers
            ):
                file_handler = RotatingFileHandler(
                    log_file, maxBytes=2 * 1024 * 1024, backupCount=3, encoding="utf-8"
                )
                file_handler.setLevel(log_level)
                file_handler.setFormatter(formatter)
                root_logger.addHandler(file_handler)
        except OSError:
            app.logger.warning("Could not initialize file logging in %s", log_dir)


def _register_error_handlers(app: Flask) -> None:
    """Register safe JSON error handlers that never expose stack traces."""

    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(_error):
        max_mb = app.config["MAX_CONTENT_LENGTH"] / (1024 * 1024)
        return (
            jsonify(
                {
                    "success": False,
                    "error": f"File exceeds the maximum allowed size of {max_mb:.1f} MB.",
                }
            ),
            413,
        )

    @app.errorhandler(404)
    def handle_not_found(_error):
        if request.path.startswith("/api/") or request.path == "/health":
            return jsonify({"success": False, "error": "Resource not found."}), 404
        return "Page not found", 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        return jsonify({"success": False, "error": "Method not allowed."}), 405

    @app.errorhandler(500)
    def handle_internal_error(_error):
        return (
            jsonify(
                {
                    "success": False,
                    "error": "An unexpected server error occurred.",
                }
            ),
            500,
        )


def _register_security_headers(app: Flask) -> None:
    """Attach basic production HTTP security headers to all responses."""

    @app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        return response


def create_app(
    config_name: str | None = None,
    config_overrides: dict[str, Any] | None = None,
    model_service: ModelService | None = None,
    load_model: bool = True,
) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    config_cls = get_config(config_name)
    app.config.from_object(config_cls)

    if config_overrides:
        app.config.update(config_overrides)

    _configure_logging(app)

    service = model_service or ModelService(app.config["MODEL_PATH"])
    if load_model and not service.is_ready:
        service.load()

    preprocessor = ImagePreprocessor(target_size=app.config["TARGET_IMAGE_SIZE"])
    prediction_service = PredictionService(
        model_service=service,
        preprocessor=preprocessor,
        class_names=app.config["CLASS_NAMES"],
    )

    app.extensions["model_service"] = service
    app.extensions["preprocessor"] = preprocessor
    app.extensions["prediction_service"] = prediction_service

    app.register_blueprint(main_bp)
    app.register_blueprint(prediction_bp)
    _register_error_handlers(app)
    _register_security_headers(app)

    return app
