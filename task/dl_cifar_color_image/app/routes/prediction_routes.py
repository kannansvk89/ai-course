"""REST API routes for health checks and CIFAR-10 image prediction."""

import logging

from flask import Blueprint, current_app, jsonify, request

from app.services.model_service import ModelNotReadyError
from app.utils.validators import ImageValidationError, validate_uploaded_image

logger = logging.getLogger(__name__)

prediction_bp = Blueprint("prediction", __name__)


@prediction_bp.get("/health")
def health_check():
    """Report application health and trained model readiness."""
    model_service = current_app.extensions["model_service"]
    is_ready = model_service.is_ready
    payload = {
        "status": "healthy" if is_ready else "degraded",
        "model_loaded": is_ready,
        "model_name": model_service.model_name,
        "input_shape": model_service.input_shape,
        "output_classes": len(current_app.config["CLASS_NAMES"]),
        "classes": list(current_app.config["CLASS_NAMES"]),
    }
    return jsonify(payload), (200 if is_ready else 503)


@prediction_bp.post("/api/predict")
def predict_image():
    """Validate uploaded color image and return CIFAR-10 class predictions."""
    model_service = current_app.extensions["model_service"]
    if not model_service.is_ready:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Model is currently unavailable. Please check server logs.",
                }
            ),
            503,
        )

    uploaded_file = request.files.get("image") or request.files.get("file")

    try:
        validated = validate_uploaded_image(
            file_storage=uploaded_file,
            max_size_bytes=current_app.config["MAX_CONTENT_LENGTH"],
            max_image_pixels=current_app.config["MAX_IMAGE_PIXELS"],
        )
        prediction_service = current_app.extensions["prediction_service"]
        result = prediction_service.predict_from_bytes(validated.content_bytes)
        logger.info(
            "Prediction completed for '%s' (%s) -> %s (%.2f%%)",
            validated.filename,
            validated.image_format,
            result["predicted_label"],
            result["confidence"],
        )
        return jsonify(result), 200
    except ImageValidationError as exc:
        logger.warning("Rejected invalid upload: %s", exc.message)
        return jsonify({"success": False, "error": exc.message}), exc.status_code
    except ModelNotReadyError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Model is not ready to serve predictions.",
                }
            ),
            503,
        )
    except Exception:  # noqa: BLE001
        logger.exception("Unexpected error during prediction request")
        return (
            jsonify(
                {
                    "success": False,
                    "error": "An internal error occurred while processing the image.",
                }
            ),
            500,
        )
