"""Input validation helpers for the Boston Housing prediction API."""

import math
from typing import Any

from app.utils.constants import EXPECTED_FEATURE_COUNT, FEATURE_NAMES, FEATURE_SPEC_MAP


class ValidationError(Exception):
    """Raised when incoming prediction payload fails schema or domain validation."""

    def __init__(self, message: str, code: str = "VALIDATION_ERROR", details: dict[str, Any] | None = None):
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details or {}


def _parse_finite_number(name: str, raw_value: Any) -> float:
    """Ensure a feature value is a valid, finite numeric value (excluding booleans)."""
    if isinstance(raw_value, bool) or not isinstance(raw_value, (int, float)):
        raise ValidationError(
            f"Feature '{name}' must be a valid numeric value.",
            details={"field": name},
        )

    numeric_value = float(raw_value)
    if not math.isfinite(numeric_value):
        raise ValidationError(
            f"Feature '{name}' must be a finite number (NaN and Infinity are not allowed).",
            details={"field": name},
        )
    return numeric_value


def _validate_domain_constraints(name: str, value: float) -> None:
    """Validate domain-level constraints for an individual Boston Housing feature."""
    spec = FEATURE_SPEC_MAP[name]

    allowed_values = spec.get("allowed_values")
    if allowed_values is not None:
        if value not in allowed_values:
            allowed_str = " or ".join(str(v) for v in allowed_values)
            raise ValidationError(
                f"Feature '{name}' must be {allowed_str}.",
                details={"field": name},
            )
        return

    min_val = spec.get("min")
    max_val = spec.get("max")
    strictly_positive = spec.get("strictly_positive", False)

    if strictly_positive and value <= (min_val if min_val is not None else 0.0):
        bound = min_val if min_val is not None else 0.0
        raise ValidationError(
            f"Feature '{name}' must be greater than {bound:g}.",
            details={"field": name},
        )
    if min_val is not None and value < min_val:
        raise ValidationError(
            f"Feature '{name}' must be greater than or equal to {min_val:g}.",
            details={"field": name},
        )
    if max_val is not None and value > max_val:
        raise ValidationError(
            f"Feature '{name}' must be less than or equal to {max_val:g}.",
            details={"field": name},
        )


def validate_prediction_payload(payload: Any) -> tuple[list[float], dict[str, float]]:
    """Validate incoming JSON payload and return ordered feature values and normalized dict.

    Enforces exact feature count (13), exact feature names, finite numeric types,
    and domain constraints, returning values in the exact training order.
    """
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object containing the 13 Boston Housing features.")

    expected_set = set(FEATURE_NAMES)
    provided_set = set(payload.keys())

    missing = [name for name in FEATURE_NAMES if name not in provided_set]
    extra = sorted(provided_set - expected_set)

    if missing and extra:
        raise ValidationError(
            f"Please provide all {EXPECTED_FEATURE_COUNT} valid numeric features. "
            f"Missing: {', '.join(missing)}. Unexpected: {', '.join(extra)}.",
            details={"missing": missing, "extra": extra},
        )
    if missing:
        raise ValidationError(
            f"Missing required feature(s): {', '.join(missing)}. All {EXPECTED_FEATURE_COUNT} features are required.",
            details={"missing": missing},
        )
    if extra:
        raise ValidationError(
            f"Unexpected extra feature(s): {', '.join(extra)}. Exactly {EXPECTED_FEATURE_COUNT} features are expected.",
            details={"extra": extra},
        )

    ordered_values: list[float] = []
    normalized_dict: dict[str, float] = {}

    for name in FEATURE_NAMES:
        numeric_value = _parse_finite_number(name, payload[name])
        _validate_domain_constraints(name, numeric_value)
        ordered_values.append(numeric_value)
        normalized_dict[name] = numeric_value

    return ordered_values, normalized_dict
