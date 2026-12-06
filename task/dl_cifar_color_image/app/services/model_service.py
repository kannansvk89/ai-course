"""Model loading and inference lifecycle management."""

from __future__ import annotations

import logging
import os
import threading
from pathlib import Path
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)


class ModelNotReadyError(RuntimeError):
    """Raised when inference is requested before a valid model is loaded."""


class ModelService:
    """Loads the trained Keras CIFAR-10 model once and provides thread-safe inference."""

    def __init__(self, model_path: str) -> None:
        self.model_path = Path(model_path)
        self._model: Any = None
        self._load_error: str | None = None
        self._lock = threading.Lock()
        self.input_shape: list[int | None] | None = None
        self.output_shape: list[int | None] | None = None

    @property
    def is_ready(self) -> bool:
        """Return True if the model has been loaded successfully."""
        return self._model is not None

    @property
    def load_error(self) -> str | None:
        """Return the last model loading error message, if any."""
        return self._load_error

    @property
    def model_name(self) -> str:
        """Return the model filename."""
        return self.model_path.name

    def load(self) -> bool:
        """Load the trained Keras model from disk once.

        Returns:
            True if model loading succeeded, False otherwise.
        """
        with self._lock:
            if self._model is not None:
                return True

            if not self.model_path.is_file():
                self._load_error = f"Model file not found at '{self.model_path}'."
                logger.error(self._load_error)
                return False

            try:
                # Suppress verbose TensorFlow informational logs unless configured otherwise
                os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
                import tensorflow as tf

                logger.info("Loading CIFAR-10 model from %s", self.model_path)
                loaded_model = tf.keras.models.load_model(
                    str(self.model_path), compile=False
                )
                self._model = loaded_model
                self._load_error = None
                self.input_shape = self._normalize_shape(loaded_model.input_shape)
                self.output_shape = self._normalize_shape(loaded_model.output_shape)
                logger.info(
                    "Model '%s' loaded successfully (input=%s, output=%s)",
                    self.model_name,
                    self.input_shape,
                    self.output_shape,
                )
                return True
            except Exception as exc:  # noqa: BLE001
                self._model = None
                self._load_error = f"Failed to load model: {exc}"
                logger.exception("Error loading model from %s", self.model_path)
                return False

    def predict(self, input_tensor: np.ndarray) -> np.ndarray:
        """Run forward inference on a preprocessed input batch.

        Args:
            input_tensor: Preprocessed float32 array of shape (1, 32, 32, 3).

        Returns:
            1D NumPy array of class probabilities of length 10.

        Raises:
            ModelNotReadyError: If the model is not loaded.
            RuntimeError: If inference fails or produces invalid output.
        """
        if not self.is_ready:
            raise ModelNotReadyError(
                self._load_error or "Model is not loaded and ready for inference."
            )

        try:
            with self._lock:
                raw_output = self._model(input_tensor, training=False)
                probabilities = np.asarray(raw_output, dtype=np.float64)
        except Exception as exc:
            logger.exception("Model inference failed")
            raise RuntimeError("Model inference failed.") from exc

        if probabilities.ndim != 2 or probabilities.shape[0] < 1:
            raise RuntimeError(
                f"Unexpected model output shape: {probabilities.shape}"
            )

        return probabilities[0]

    @staticmethod
    def _normalize_shape(shape: Any) -> list[int | None] | None:
        if shape is None:
            return None
        return [int(dim) if dim is not None else None for dim in shape]
