"""Unit and real-model integration tests for ModelService and PredictionService."""

from __future__ import annotations

import numpy as np

from app.config import CIFAR10_CLASSES, get_config
from app.services.model_service import ModelService
from app.services.prediction_service import PredictionService
from app.utils.image_preprocessor import ImagePreprocessor
from tests.conftest import MockModelService, make_image_bytes


def test_prediction_service_formats_top3_and_all_probabilities():
    mock_service = MockModelService(ready=True)
    preprocessor = ImagePreprocessor(target_size=(32, 32))
    prediction_service = PredictionService(mock_service, preprocessor, CIFAR10_CLASSES)

    raw_bytes = make_image_bytes("PNG", size=(48, 48))
    result = prediction_service.predict_from_bytes(raw_bytes)

    assert result["success"] is True
    assert result["predicted_class_id"] == 9
    assert result["predicted_label"] == "Truck"
    assert result["confidence"] == 85.0
    assert len(result["top_predictions"]) == 3
    assert result["top_predictions"][0]["label"] == "Truck"
    assert len(result["probabilities"]) == 10
    assert len(result["class_probabilities"]) == 10
    assert np.isclose(sum(result["probabilities"].values()), 1.0, atol=1e-4)


def test_real_cifar10_model_loads_and_predicts_valid_probabilities():
    cfg = get_config("testing")
    model_service = ModelService(cfg.MODEL_PATH)

    loaded = model_service.load()
    assert loaded is True, model_service.load_error
    assert model_service.is_ready is True
    assert model_service.input_shape == [None, 32, 32, 3]
    assert model_service.output_shape == [None, 10]

    preprocessor = ImagePreprocessor(target_size=(32, 32))
    prediction_service = PredictionService(model_service, preprocessor, CIFAR10_CLASSES)
    raw_bytes = make_image_bytes("JPEG", size=(100, 100), color=(30, 90, 180))

    result = prediction_service.predict_from_bytes(raw_bytes)
    assert result["success"] is True
    assert result["predicted_label"] in CIFAR10_CLASSES
    assert 0.0 <= result["confidence"] <= 100.0
    probs = list(result["probabilities"].values())
    assert len(probs) == 10
    assert all(0.0 <= p <= 1.0 for p in probs)
    assert np.isclose(sum(probs), 1.0, atol=1e-3)
