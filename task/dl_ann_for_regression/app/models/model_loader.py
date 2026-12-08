"""Singleton-style loader for the pre-trained Keras H5 model and scikit-learn scaler."""

import logging
import os
import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib

from app.utils.constants import EXPECTED_FEATURE_COUNT

logger = logging.getLogger(__name__)


@dataclass
class ModelArtifacts:
    """Holds loaded ML model, preprocessing scaler, and load diagnostics."""

    model: Any = None
    scaler: Any = None
    model_path: str = ""
    scaler_path: str = ""
    loaded: bool = False
    error: str | None = None
    input_features: int = EXPECTED_FEATURE_COUNT
    model_summary_info: dict[str, Any] | None = None

    @property
    def is_ready(self) -> bool:
        """Return True when both model and scaler are loaded and validated."""
        return self.loaded and self.model is not None and self.scaler is not None


def _load_scaler(scaler_path: Path) -> Any:
    """Load the fitted preprocessing scaler using joblib with pickle fallback."""
    if not scaler_path.is_file():
        raise FileNotFoundError("Preprocessing scaler file was not found.")

    try:
        scaler = joblib.load(scaler_path)
    except Exception:
        with scaler_path.open("rb") as fh:
            scaler = pickle.load(fh)

    n_features = getattr(scaler, "n_features_in_", None)
    if n_features is not None and int(n_features) != EXPECTED_FEATURE_COUNT:
        raise ValueError(
            f"Scaler expects {n_features} features, expected {EXPECTED_FEATURE_COUNT}."
        )
    if not hasattr(scaler, "transform"):
        raise ValueError("Loaded scaler artifact does not implement transform().")
    return scaler


def _load_keras_model(model_path: Path) -> Any:
    """Load the pre-trained Keras H5 model without recompiling legacy training metrics."""
    if not model_path.is_file():
        raise FileNotFoundError("Trained Keras model file was not found.")

    # Reduce TensorFlow startup noise while preserving warnings/errors.
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    import tensorflow as tf

    # compile=False avoids deserialization issues with legacy metric identifiers (e.g. keras.metrics.mse)
    # while keeping exact model weights and architecture intact for inference.
    model = tf.keras.models.load_model(str(model_path), compile=False)

    input_shape = getattr(model, "input_shape", None)
    if not input_shape or input_shape[-1] != EXPECTED_FEATURE_COUNT:
        raise ValueError(
            f"Model expects input feature dimension {input_shape}, expected {EXPECTED_FEATURE_COUNT}."
        )
    return model


def load_artifacts(model_path_str: str, scaler_path_str: str) -> ModelArtifacts:
    """Load the Keras model and fitted scaler once during Flask application startup."""
    model_path = Path(model_path_str)
    scaler_path = Path(scaler_path_str)
    artifacts = ModelArtifacts(
        model_path=model_path.name,
        scaler_path=scaler_path.name,
    )

    try:
        scaler = _load_scaler(scaler_path)
        model = _load_keras_model(model_path)

        artifacts.scaler = scaler
        artifacts.model = model
        artifacts.loaded = True
        artifacts.error = None
        artifacts.model_summary_info = {
            "model_name": getattr(model, "name", "keras_model"),
            "layers": len(getattr(model, "layers", [])),
            "total_params": int(model.count_params()) if hasattr(model, "count_params") else None,
            "scaler_type": type(scaler).__name__,
            "input_shape": list(model.input_shape) if getattr(model, "input_shape", None) else None,
            "output_shape": list(model.output_shape) if getattr(model, "output_shape", None) else None,
        }
        logger.info(
            "ML artifacts loaded successfully (model=%s, scaler=%s, params=%s)",
            artifacts.model_path,
            artifacts.scaler_path,
            artifacts.model_summary_info.get("total_params"),
        )
    except Exception as exc:
        artifacts.loaded = False
        artifacts.model = None
        artifacts.scaler = None
        artifacts.error = "Model or preprocessing artifact failed to load."
        logger.exception("Failed to load ML artifacts: %s", exc)

    return artifacts
