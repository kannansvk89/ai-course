"""Request and response schemas for consistent API serialization."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PredictionResult:
    """Structured result from the Keras regression model."""

    prediction: float
    predicted_value_usd: int
    unit: str = "USD"
    message: str = "Prediction generated successfully"

    def to_dict(self) -> dict[str, Any]:
        """Serialize successful prediction payload."""
        return {
            "success": True,
            "prediction": self.prediction,
            "predicted_value_usd": self.predicted_value_usd,
            "unit": self.unit,
            "message": self.message,
        }


def error_response_payload(code: str, message: str) -> dict[str, Any]:
    """Build a consistent JSON error envelope without exposing internal details."""
    return {
        "success": False,
        "error": {
            "code": code,
            "message": message,
        },
    }
