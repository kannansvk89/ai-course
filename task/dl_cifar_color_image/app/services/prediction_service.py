"""High-level prediction orchestration combining preprocessing and model inference."""

from __future__ import annotations

from typing import Any

import numpy as np

from app.config import CIFAR10_CLASSES
from app.services.model_service import ModelService
from app.utils.image_preprocessor import ImagePreprocessor


class PredictionService:
    """Coordinates image preprocessing, model inference, and response formatting."""

    def __init__(
        self,
        model_service: ModelService,
        preprocessor: ImagePreprocessor,
        class_names: tuple[str, ...] = CIFAR10_CLASSES,
    ) -> None:
        self.model_service = model_service
        self.preprocessor = preprocessor
        self.class_names = class_names

    def predict_from_bytes(self, image_bytes: bytes) -> dict[str, Any]:
        """Preprocess uploaded image bytes and return structured CIFAR-10 predictions.

        Args:
            image_bytes: Validated raw image bytes.

        Returns:
            Dictionary containing predicted class, confidence, top-3 predictions,
            and full 10-class probability distribution.
        """
        tensor = self.preprocessor.preprocess(image_bytes)
        probabilities = self.model_service.predict(tensor)
        probs = self._normalize_probabilities(probabilities)

        if len(probs) != len(self.class_names):
            raise RuntimeError(
                f"Expected {len(self.class_names)} class probabilities, got {len(probs)}."
            )

        ranked_indices = np.argsort(probs)[::-1]
        best_idx = int(ranked_indices[0])
        best_confidence = round(float(probs[best_idx]) * 100.0, 2)

        top_predictions = [
            {
                "class_id": int(idx),
                "label": self.class_names[int(idx)],
                "confidence": round(float(probs[int(idx)]) * 100.0, 2),
            }
            for idx in ranked_indices[:3]
        ]

        prob_map = {
            self.class_names[idx]: round(float(probs[idx]), 6)
            for idx in range(len(self.class_names))
        }

        class_probabilities = [
            {
                "class_id": idx,
                "label": self.class_names[idx],
                "probability": round(float(probs[idx]), 6),
                "confidence": round(float(probs[idx]) * 100.0, 2),
            }
            for idx in range(len(self.class_names))
        ]

        return {
            "success": True,
            "predicted_class_id": best_idx,
            "predicted_label": self.class_names[best_idx],
            "confidence": best_confidence,
            "top_predictions": top_predictions,
            "probabilities": prob_map,
            "class_probabilities": class_probabilities,
        }

    @staticmethod
    def _normalize_probabilities(raw_probs: np.ndarray) -> np.ndarray:
        """Ensure output vector is finite, non-negative, and sums to 1.0."""
        probs = np.clip(np.asarray(raw_probs, dtype=np.float64), 0.0, None)
        total = float(np.sum(probs))
        if not np.isfinite(total) or total <= 0.0:
            raise RuntimeError("Model returned invalid probability distribution.")
        return probs / total
