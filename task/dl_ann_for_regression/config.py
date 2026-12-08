"""Application configuration settings loaded from environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _resolve_artifact_path(env_var: str, candidates: list[Path]) -> str:
    """Resolve an artifact path from env var or first existing candidate path."""
    override = os.environ.get(env_var, "").strip()
    if override:
        override_path = Path(override)
        if not override_path.is_absolute():
            override_path = BASE_DIR / override_path
        return str(override_path)

    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return str(candidates[0])


class BaseConfig:
    """Base configuration shared across all environments."""

    APP_NAME = "HomePrice AI"
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production-dev-only")
    DEBUG = False
    TESTING = False

    # Limit incoming JSON payload size (64 KB is generous for 13 numeric features)
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 65536))
    JSON_SORT_KEYS = False

    # Artifact paths (prefer existing root artifacts, fall back to ml/ subdirectories)
    MODEL_PATH = _resolve_artifact_path(
        "MODEL_PATH",
        [
            BASE_DIR / "boston_housing_price_intelligence.h5",
            BASE_DIR / "ml" / "model" / "boston_housing_price_intelligence.h5",
            BASE_DIR / "ml" / "model" / "boston_housing_model.h5",
        ],
    )
    SCALER_PATH = _resolve_artifact_path(
        "SCALER_PATH",
        [
            BASE_DIR / "scaler.pkl",
            BASE_DIR / "ml" / "preprocessing" / "scaler.pkl",
        ],
    )

    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()


class DevelopmentConfig(BaseConfig):
    """Local development configuration."""

    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"


class TestingConfig(BaseConfig):
    """Automated testing configuration."""

    TESTING = True
    DEBUG = False
    LOG_LEVEL = "WARNING"


class ProductionConfig(BaseConfig):
    """Production configuration (never enables debug mode)."""

    DEBUG = False
    TESTING = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(env_name: str | None = None):
    """Return the configuration class matching FLASK_ENV or env_name."""
    resolved = (env_name or os.environ.get("FLASK_ENV") or "production").lower()
    return CONFIG_MAP.get(resolved, ProductionConfig)
