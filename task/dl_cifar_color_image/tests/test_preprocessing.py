"""Unit tests for CIFAR-10 image preprocessing and upload validation."""

from __future__ import annotations

import io
import numpy as np
import pytest
from PIL import Image
from werkzeug.datastructures import FileStorage

from app.utils.image_preprocessor import ImagePreprocessor
from app.utils.validators import ImageValidationError, validate_uploaded_image
from tests.conftest import make_image_bytes


def test_preprocessor_outputs_expected_shape_and_range():
    preprocessor = ImagePreprocessor(target_size=(32, 32))
    raw_bytes = make_image_bytes("PNG", size=(120, 80), mode="RGB", color=(255, 128, 0))

    tensor = preprocessor.preprocess(raw_bytes)

    assert tensor.shape == (1, 32, 32, 3)
    assert tensor.dtype == np.float32
    assert float(tensor.min()) >= 0.0
    assert float(tensor.max()) <= 1.0
    assert np.isclose(tensor[0, 0, 0, 0], 1.0, atol=1e-3)
    assert np.isclose(tensor[0, 0, 0, 1], 128.0 / 255.0, atol=1e-2)
    assert np.isclose(tensor[0, 0, 0, 2], 0.0, atol=1e-3)


def test_preprocessor_converts_rgba_and_grayscale_to_rgb():
    preprocessor = ImagePreprocessor(target_size=(32, 32))

    rgba_bytes = make_image_bytes("PNG", size=(50, 50), mode="RGBA", color=(10, 20, 30, 0))
    rgba_tensor = preprocessor.preprocess(rgba_bytes)
    assert rgba_tensor.shape == (1, 32, 32, 3)
    # Fully transparent pixels should composite cleanly onto white background
    assert np.allclose(rgba_tensor, 1.0, atol=1e-3)

    gray_bytes = make_image_bytes("PNG", size=(40, 40), mode="L", color=100)
    gray_tensor = preprocessor.preprocess(gray_bytes)
    assert gray_tensor.shape == (1, 32, 32, 3)


def test_validator_accepts_valid_images():
    for ext, fmt in [("png", "PNG"), ("jpg", "JPEG"), ("webp", "WEBP")]:
        raw = make_image_bytes(fmt)
        storage = FileStorage(stream=io.BytesIO(raw), filename=f"sample.{ext}")
        validated = validate_uploaded_image(storage, max_size_bytes=5 * 1024 * 1024)
        assert validated.filename == f"sample.{ext}"
        assert validated.image_format == fmt


def test_validator_rejects_spoofed_extension_and_corrupted_bytes():
    fake_png = FileStorage(stream=io.BytesIO(b"not-really-a-png"), filename="bad.png")
    with pytest.raises(ImageValidationError) as exc_info:
        validate_uploaded_image(fake_png, max_size_bytes=5 * 1024 * 1024)
    assert exc_info.value.status_code == 400


def test_validator_rejects_oversized_payload():
    raw = make_image_bytes("PNG", size=(64, 64))
    storage = FileStorage(stream=io.BytesIO(raw), filename="big.png")
    with pytest.raises(ImageValidationError) as exc_info:
        validate_uploaded_image(storage, max_size_bytes=10)
    assert exc_info.value.status_code == 413


def test_validator_sanitizes_path_traversal_filename():
    raw = make_image_bytes("PNG")
    storage = FileStorage(stream=io.BytesIO(raw), filename="../../etc/truck.png")
    validated = validate_uploaded_image(storage, max_size_bytes=5 * 1024 * 1024)
    assert "/" not in validated.filename
    assert "\\" not in validated.filename
    assert validated.filename == "etc_truck.png"
