"""API and UI route tests for the Boston Housing Price Prediction web app."""

from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pytest

from app import create_app
from app.models.model_loader import ModelArtifacts, load_artifacts
from app.utils.constants import FEATURE_NAMES, SAMPLE_PROFILES
from config import TestingConfig


@pytest.fixture(scope="module")
def loaded_artifacts():
    return load_artifacts(TestingConfig.MODEL_PATH, TestingConfig.SCALER_PATH)


@pytest.fixture()
def client(loaded_artifacts):
    app = create_app("testing", artifacts=loaded_artifacts)
    return app.test_client()


@pytest.fixture()
def broken_client():
    broken = ModelArtifacts(
        loaded=False,
        model_path="missing.h5",
        scaler_path="missing.pkl",
        error="Model or preprocessing artifact failed to load.",
    )
    app = create_app("testing", artifacts=broken)
    return app.test_client()


def test_dashboard_page_renders_all_controls(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)

    assert "HomePrice AI" in html
    for feature in FEATURE_NAMES:
        assert f'name="{feature}"' in html

    # Verify independent clear/reset buttons & mode buttons exist
    assert 'id="resetFormBtn"' in html
    assert 'id="predictSubmitBtn"' in html
    assert 'id="clearPredictionBtn"' in html
    assert 'id="clearHistoryBtn"' in html
    assert 'id="confirmClearHistoryBtn"' in html
    assert 'id="modeManualBtn"' in html
    assert 'id="modeSampleBtn"' in html


def test_health_endpoint_healthy(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["status"] == "healthy"
    assert data["model_loaded"] is True
    assert data["expected_features"] == 13


def test_health_endpoint_when_model_failed_to_load(broken_client):
    response = broken_client.get("/api/health")
    assert response.status_code == 503
    data = response.get_json()
    assert data["success"] is False
    assert data["status"] == "degraded"
    assert data["model_loaded"] is False


def test_predict_api_success(client):
    payload = dict(SAMPLE_PROFILES["high"]["values"])
    response = client.post("/api/predict", json=payload)
    assert response.status_code == 200
    data = response.get_json()

    assert data["success"] is True
    assert isinstance(data["prediction"], float)
    assert data["predicted_value_usd"] == int(round(data["prediction"] * 1000))
    assert data["unit"] == "USD"
    assert data["message"] == "Prediction generated successfully"


def test_predict_api_missing_features(client):
    payload = dict(SAMPLE_PROFILES["medium"]["values"])
    del payload["CRIM"]

    response = client.post("/api/predict", json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert "CRIM" in data["error"]["message"]


def test_predict_api_extra_features(client):
    payload = dict(SAMPLE_PROFILES["medium"]["values"])
    payload["EXTRA_FEATURE"] = 123

    response = client.post("/api/predict", json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert "EXTRA_FEATURE" in data["error"]["message"]


def test_predict_api_invalid_numeric_values(client):
    payload = dict(SAMPLE_PROFILES["medium"]["values"])
    payload["RM"] = "six"

    response = client.post("/api/predict", json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"


def test_predict_api_nan_and_infinity_rejected(client):
    raw_json_nan = (
        '{"CRIM": 0.2, "ZN": 0.0, "INDUS": 7.38, "CHAS": 0, "NOX": NaN, '
        '"RM": 6.2, "AGE": 45.1, "DIS": 4.49, "RAD": 5, "TAX": 287.0, '
        '"PTRATIO": 19.6, "B": 395.58, "LSTAT": 12.87}'
    )
    resp_nan = client.post("/api/predict", data=raw_json_nan, content_type="application/json")
    assert resp_nan.status_code == 400
    assert resp_nan.get_json()["error"]["code"] == "VALIDATION_ERROR"

    raw_json_inf = raw_json_nan.replace("NaN", "Infinity")
    resp_inf = client.post("/api/predict", data=raw_json_inf, content_type="application/json")
    assert resp_inf.status_code == 400
    assert resp_inf.get_json()["error"]["code"] == "VALIDATION_ERROR"


def test_predict_api_model_unavailable_returns_503(broken_client):
    payload = dict(SAMPLE_PROFILES["low"]["values"])
    response = broken_client.post("/api/predict", json=payload)
    assert response.status_code == 503
    data = response.get_json()
    assert data["success"] is False
    assert data["error"]["code"] == "MODEL_UNAVAILABLE"


def test_predict_api_internal_inference_error_does_not_leak_paths():
    mock_scaler = MagicMock()
    mock_scaler.transform.return_value = np.zeros((1, 13), dtype=np.float32)
    mock_model = MagicMock()
    mock_model.predict.side_effect = OSError("C:\\secret\\internal\\path\\model.h5 failed")

    artifacts = ModelArtifacts(model=mock_model, scaler=mock_scaler, loaded=True)
    app = create_app("testing", artifacts=artifacts)
    test_client = app.test_client()

    response = test_client.post("/api/predict", json=dict(SAMPLE_PROFILES["low"]["values"]))
    assert response.status_code == 500
    data = response.get_json()
    assert data["success"] is False
    assert data["error"]["code"] == "PREDICTION_ERROR"
    assert "secret" not in data["error"]["message"].lower()
    assert "c:\\" not in data["error"]["message"].lower()


def test_frontend_reset_and_clear_actions_present():
    """Verify frontend script implements all three independent clear actions cleanly."""
    js_path = Path("app/static/js/app.js")
    js_text = js_path.read_text(encoding="utf-8")

    assert "function clearFormInputs()" in js_text
    assert "function clearPredictionResult()" in js_text
    assert "function clearPredictionHistory()" in js_text
    assert "sessionStorage.removeItem(HISTORY_STORAGE_KEY)" in js_text
    assert "clearConfirmModal.show()" in js_text
