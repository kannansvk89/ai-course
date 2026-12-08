"""Unit and integration tests for model loading and prediction service."""

from unittest.mock import MagicMock

import numpy as np
import pytest

from app.models.model_loader import ModelArtifacts, load_artifacts
from app.services.prediction_service import (
    ModelUnavailableError,
    PredictionInferenceError,
    PredictionService,
)
from app.utils.constants import SAMPLE_PROFILES
from config import TestingConfig


def test_load_artifacts_real_model_and_scaler():
    artifacts = load_artifacts(TestingConfig.MODEL_PATH, TestingConfig.SCALER_PATH)
    assert artifacts.is_ready is True
    assert artifacts.loaded is True
    assert artifacts.error is None
    assert artifacts.input_features == 13
    assert artifacts.model_summary_info["total_params"] == 3521


def test_load_artifacts_missing_files_fails_gracefully():
    artifacts = load_artifacts("nonexistent_model.h5", "nonexistent_scaler.pkl")
    assert artifacts.is_ready is False
    assert artifacts.loaded is False
    assert artifacts.model is None
    assert artifacts.scaler is None
    assert artifacts.error is not None


def test_prediction_service_with_real_artifacts_does_not_refit_scaler():
    artifacts = load_artifacts(TestingConfig.MODEL_PATH, TestingConfig.SCALER_PATH)
    original_mean = artifacts.scaler.mean_.copy()
    original_scale = artifacts.scaler.scale_.copy()

    service = PredictionService(artifacts)
    result = service.predict(SAMPLE_PROFILES["medium"]["values"])

    assert result.unit == "USD"
    assert isinstance(result.prediction, float)
    assert 5.0 <= result.prediction <= 60.0
    assert result.predicted_value_usd == int(round(result.prediction * 1000))
    np.testing.assert_allclose(artifacts.scaler.mean_, original_mean)
    np.testing.assert_allclose(artifacts.scaler.scale_, original_scale)


def test_prediction_service_raises_when_model_unavailable():
    unavailable = ModelArtifacts(loaded=False, error="Missing file")
    service = PredictionService(unavailable)

    with pytest.raises(ModelUnavailableError):
        service.predict(SAMPLE_PROFILES["low"]["values"])


def test_prediction_service_raises_on_nan_output():
    mock_scaler = MagicMock()
    mock_scaler.transform.return_value = np.zeros((1, 13), dtype=np.float32)
    mock_model = MagicMock()
    mock_model.predict.return_value = np.array([[np.nan]], dtype=np.float32)

    artifacts = ModelArtifacts(model=mock_model, scaler=mock_scaler, loaded=True)
    service = PredictionService(artifacts)

    with pytest.raises(PredictionInferenceError):
        service.predict(SAMPLE_PROFILES["high"]["values"])


def test_prediction_service_raises_on_inference_exception():
    mock_scaler = MagicMock()
    mock_scaler.transform.side_effect = RuntimeError("Scaler crash")
    mock_model = MagicMock()

    artifacts = ModelArtifacts(model=mock_model, scaler=mock_scaler, loaded=True)
    service = PredictionService(artifacts)

    with pytest.raises(PredictionInferenceError):
        service.predict(SAMPLE_PROFILES["custom"]["values"])
