"""Unit tests for 13-feature input validation."""

import math
import pytest

from app.utils.constants import FEATURE_NAMES, SAMPLE_PROFILES
from app.utils.validators import ValidationError, validate_prediction_payload


def _valid_payload() -> dict:
    return dict(SAMPLE_PROFILES["medium"]["values"])


def test_validate_valid_payload_preserves_exact_order():
    payload = _valid_payload()
    # Reverse key insertion order to verify output order always follows FEATURE_NAMES
    reversed_payload = {k: payload[k] for k in reversed(FEATURE_NAMES)}

    ordered_values, normalized = validate_prediction_payload(reversed_payload)
    assert len(ordered_values) == 13
    assert list(normalized.keys()) == list(FEATURE_NAMES)
    assert ordered_values == [float(payload[name]) for name in FEATURE_NAMES]


def test_validate_missing_features_raises_error():
    payload = _valid_payload()
    del payload["RM"]
    del payload["LSTAT"]

    with pytest.raises(ValidationError) as exc_info:
        validate_prediction_payload(payload)

    assert exc_info.value.code == "VALIDATION_ERROR"
    assert "RM" in exc_info.value.message
    assert "LSTAT" in exc_info.value.message


def test_validate_extra_features_raises_error():
    payload = _valid_payload()
    payload["EXTRA_COL"] = 42.0

    with pytest.raises(ValidationError) as exc_info:
        validate_prediction_payload(payload)

    assert exc_info.value.code == "VALIDATION_ERROR"
    assert "EXTRA_COL" in exc_info.value.message


@pytest.mark.parametrize(
    "field,bad_value",
    [
        ("CRIM", "not-a-number"),
        ("CRIM", None),
        ("CRIM", True),
        ("RM", [6.2]),
        ("CRIM", -0.5),
        ("CHAS", 2),
        ("CHAS", 0.5),
        ("AGE", 105.0),
        ("RM", 0.0),
        ("DIS", -1.0),
        ("LSTAT", 101.0),
    ],
)
def test_validate_invalid_numeric_and_domain_values(field, bad_value):
    payload = _valid_payload()
    payload[field] = bad_value

    with pytest.raises(ValidationError) as exc_info:
        validate_prediction_payload(payload)

    assert exc_info.value.code == "VALIDATION_ERROR"
    assert field in exc_info.value.message


@pytest.mark.parametrize("bad_float", [math.nan, math.inf, -math.inf])
def test_validate_nan_and_infinity_rejected(bad_float):
    payload = _valid_payload()
    payload["NOX"] = bad_float

    with pytest.raises(ValidationError) as exc_info:
        validate_prediction_payload(payload)

    assert exc_info.value.code == "VALIDATION_ERROR"
    assert "finite" in exc_info.value.message.lower()


def test_validate_non_dict_payload_rejected():
    with pytest.raises(ValidationError):
        validate_prediction_payload([1, 2, 3])
