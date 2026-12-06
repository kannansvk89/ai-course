"""Shared pytest fixtures for VisionAI CIFAR-10 tests."""

from __future__ import annotations

import io
from typing import Any

import numpy as np
import pytest
from PIL import Image

from app import create_app


class MockModelService:
    """Fast deterministic mock of ModelService for route and service tests."""

    def __init__(self, ready: bool = True, probs: np.ndarray | None = None) -> None:
        self._ready = ready
        self.model_name = "cifar10.intelligence1.h5"
        self.input_shape = [None, 32, 32, 3]
        self.output_shape = [None, 10]
        self._probs = (
            probs
            if probs is not None
            else np.array(
                [0.01, 0.05, 0.01, 0.01, 0.01, 0.01, 0.01, 0.02, 0.02, 0.85],
                dtype=np.float64,
            )
        )

    @property
    def is_ready(self) -> bool:
        return self._ready

    def load(self) -> bool:
        return self._ready

    def predict(self, input_tensor: np.ndarray) -> np.ndarray:
        assert input_tensor.shape == (1, 32, 32, 3)
        return self._probs


def make_image_bytes(
    image_format: str = "PNG",
    size: tuple[int, int] = (64, 48),
    mode: str = "RGB",
    color: Any = (40, 120, 220),
) -> bytes:
    """Create in-memory encoded image bytes for tests."""
    buf = io.BytesIO()
    img = Image.new(mode, size, color)
    img.save(buf, format=image_format)
    return buf.getvalue()


@pytest.fixture
def mock_app():
    """Flask app fixture backed by MockModelService."""
    app = create_app(
        config_name="testing",
        config_overrides={"MAX_CONTENT_LENGTH": 512 * 1024},
        model_service=MockModelService(ready=True),
        load_model=False,
    )
    return app


@pytest.fixture
def client(mock_app):
    """Flask test client fixture with ready mock model."""
    return mock_app.test_client()


@pytest.fixture
def degraded_client():
    """Flask test client fixture simulating missing/unloaded model."""
    app = create_app(
        config_name="testing",
        model_service=MockModelService(ready=False),
        load_model=False,
    )
    return app.test_client()
