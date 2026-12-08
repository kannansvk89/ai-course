"""REST API routes for health checks and housing price predictions."""

import logging

from flask import Blueprint, current_app, jsonify, request

from app.schemas.prediction_schema import error_response_payload
from app.services.prediction_service import (
    ModelUnavailableError,
    PredictionInferenceError,
)
from app.utils.validators import ValidationError

logger = logging.getLogger(__name__)

prediction_bp = Blueprint("prediction_api", __name__, url_prefix="/api")


@prediction_bp.get("/health")
def health_check():
    """Return application and ML model readiness status."""
    prediction_service = current_app.extensions["prediction_service"]
    status_info = prediction_service.get_status()
    is_healthy = bool(status_info.get("model_loaded"))
    http_code = 200 if is_healthy else 503

    return (
        jsonify(
            {
                "success": is_healthy,
                "status": "healthy" if is_healthy else "degraded",
                "model_loaded": is_healthy,
                "expected_features": status_info.get("expected_features"),
                "model_artifact": status_info.get("model_artifact"),
                "scaler_artifact": status_info.get("scaler_artifact"),
                "architecture": status_info.get("architecture"),
                "message": (
                    "Model and preprocessing pipeline are ready."
                    if is_healthy
                    else "Model artifacts are unavailable."
                ),
            }
        ),
        http_code,
    )


@prediction_bp.post("/predict")
def predict():
    """Validate 13 Boston Housing features and return predicted MEDV value."""
    if not request.is_json:
        return (
            jsonify(
                error_response_payload(
                    "UNSUPPORTED_MEDIA_TYPE",
                    "Request Content-Type must be application/json.",
                )
            ),
            400,
        )

    payload = request.get_json(silent=True)
    if payload is None:
        return (
            jsonify(
                error_response_payload(
                    "INVALID_JSON",
                    "Malformed or empty JSON payload.",
                )
            ),
            400,
        )

    prediction_service = current_app.extensions["prediction_service"]

    try:
        result = prediction_service.predict(payload)
        return jsonify(result.to_dict()), 200
    except ValidationError as exc:
        logger.warning("Prediction validation error: %s", exc.message)
        return jsonify(error_response_payload(exc.code, exc.message)), 400
    except ModelUnavailableError as exc:
        logger.error("Prediction rejected - model unavailable: %s", exc)
        return jsonify(error_response_payload("MODEL_UNAVAILABLE", str(exc))), 503
    except PredictionInferenceError as exc:
        logger.error("Prediction inference error: %s", exc)
        return jsonify(error_response_payload("PREDICTION_ERROR", str(exc))), 500
    except Exception:
        logger.exception("Unexpected error during prediction request.")
        return (
            jsonify(
                error_response_payload(
                    "INTERNAL_ERROR",
                    "An unexpected error occurred while processing the prediction.",
                )
            ),
            500,
        )
