"""Flask route and API error-handling tests."""

from __future__ import annotations

import io

from tests.conftest import make_image_bytes


def test_index_route_renders_successfully(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"VisionAI" in response.data
    assert b"Model Ready" in response.data


def test_health_endpoint_healthy_and_degraded(client, degraded_client):
    ok_resp = client.get("/health")
    assert ok_resp.status_code == 200
    ok_data = ok_resp.get_json()
    assert ok_data["status"] == "healthy"
    assert ok_data["model_loaded"] is True
    assert ok_data["output_classes"] == 10

    bad_resp = degraded_client.get("/health")
    assert bad_resp.status_code == 503
    bad_data = bad_resp.get_json()
    assert bad_data["status"] == "degraded"
    assert bad_data["model_loaded"] is False


def test_predict_valid_png_and_jpg_and_webp(client):
    for ext, fmt, mime in [
        ("png", "PNG", "image/png"),
        ("jpg", "JPEG", "image/jpeg"),
        ("webp", "WEBP", "image/webp"),
    ]:
        raw = make_image_bytes(fmt, size=(90, 70))
        response = client.post(
            "/api/predict",
            data={"image": (io.BytesIO(raw), f"test.{ext}", mime)},
            content_type="multipart/form-data",
        )
        assert response.status_code == 200
        payload = response.get_json()
        assert payload["success"] is True
        assert "predicted_class_id" in payload
        assert "predicted_label" in payload
        assert "confidence" in payload
        assert len(payload["top_predictions"]) == 3
        assert len(payload["probabilities"]) == 10
        assert len(payload["class_probabilities"]) == 10


def test_predict_rejects_missing_and_unsupported_and_corrupted_files(client):
    missing_resp = client.post("/api/predict", data={}, content_type="multipart/form-data")
    assert missing_resp.status_code == 400
    assert missing_resp.get_json()["success"] is False

    txt_resp = client.post(
        "/api/predict",
        data={"image": (io.BytesIO(b"hello"), "notes.txt", "text/plain")},
        content_type="multipart/form-data",
    )
    assert txt_resp.status_code == 400
    assert "Unsupported file type" in txt_resp.get_json()["error"]

    corrupt_resp = client.post(
        "/api/predict",
        data={"image": (io.BytesIO(b"\x89PNG\r\n\x1a\ncorrupted"), "broken.png", "image/png")},
        content_type="multipart/form-data",
    )
    assert corrupt_resp.status_code == 400
    assert corrupt_resp.get_json()["success"] is False


def test_predict_rejects_oversized_upload(client):
    oversized = b"\x00" * (600 * 1024)  # Limit in mock_app is 512 KB
    response = client.post(
        "/api/predict",
        data={"image": (io.BytesIO(oversized), "huge.png", "image/png")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 413
    assert response.get_json()["success"] is False


def test_predict_returns_503_when_model_unavailable(degraded_client):
    raw = make_image_bytes("PNG")
    response = degraded_client.post(
        "/api/predict",
        data={"image": (io.BytesIO(raw), "car.png", "image/png")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 503
    assert response.get_json()["success"] is False
