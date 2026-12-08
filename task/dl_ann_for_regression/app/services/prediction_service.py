"""Prediction service orchestrating validation, scaling, and Keras inference."""

import logging
import math
from typing import Any

import numpy as np

from app.models.model_loader import ModelArtifacts
from app.schemas.prediction_schema import PredictionResult
from app.utils.validators import validate_prediction_payload

logger = logging.getLogger(__name__)


class ModelUnavailableError(Exception):
    """Raised when the ML model or scaler is not ready to serve requests."""


class PredictionInferenceError(Exception):
    """Raised when preprocessing or model inference fails unexpectedly."""


class PredictionService:
    """Applies the exact training scaler and runs inference on the loaded Keras model."""

    def __init__(self, artifacts: ModelArtifacts) -> None:
        self._artifacts = artifacts

    def get_status(self) -> dict[str, Any]:
        """Return safe model readiness metadata without exposing internal filesystem paths."""
        return {
            "model_loaded": self._artifacts.is_ready,
            "status": "loaded" if self._artifacts.is_ready else "error",
            "expected_features": self._artifacts.input_features,
            "model_artifact": self._artifacts.model_path,
            "scaler_artifact": self._artifacts.scaler_path,
            "architecture": self._artifacts.model_summary_info if self._artifacts.is_ready else None,
            "error": None if self._artifacts.is_ready else self._artifacts.error,
        }

    def predict(self, payload: Any) -> PredictionResult:
        """Validate features, apply fitted StandardScaler, and predict MEDV."""
        ordered_values, _ = validate_prediction_payload(payload)

        if not self._artifacts.is_ready:
            logger.error("Prediction attempted while model artifacts are unavailable.")
            raise ModelUnavailableError("Prediction service is currently unavailable because the model is not loaded.")

        try:
            raw_array = np.array([ordered_values], dtype=np.float32)
            scaled_array = self._artifacts.scaler.transform(raw_array)
            prediction_matrix = self._artifacts.model.predict(scaled_array, verbose=0)
            raw_medv = float(np.asarray(prediction_matrix).reshape(-1)[0])
        except Exception as exc:
            logger.exception("Model inference failed: %s", exc)
            raise PredictionInferenceError("Unable to generate prediction due to an internal inference error.") from exc

        if not math.isfinite(raw_medv):
            logger.error("Model produced non-finite prediction output: %s", raw_medv)
            raise PredictionInferenceError("Model produced an invalid numerical prediction.")

        formatted_medv = round(raw_medv, 2)
        predicted_value_usd = int(round(formatted_medv * 1000))

        return PredictionResult(
            prediction=formatted_medv,
            predicted_value_usd=predicted_value_usd,
        )
