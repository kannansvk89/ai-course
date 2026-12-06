"""Application configuration classes and CIFAR-10 domain constants."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

CIFAR10_CLASSES = (
    "Airplane",
    "Automobile",
    "Bird",
    "Cat",
    "Deer",
    "Dog",
    "Frog",
    "Horse",
    "Ship",
    "Truck",
)

ALLOWED_EXTENSIONS = frozenset({"png", "jpg", "jpeg", "webp"})
ALLOWED_PIL_FORMATS = frozenset({"PNG", "JPEG", "WEBP"})


def _resolve_model_path(raw_path: str) -> str:
    path = Path(raw_path)
    if not path.is_absolute():
        path = BASE_DIR / path
    return str(path)


class BaseConfig:
    """Base configuration shared across all environments."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-insecure-change-in-production")
    DEBUG = False
    TESTING = False

    MODEL_PATH = _resolve_model_path(
        os.environ.get("MODEL_PATH", "models/cifar10.intelligence1.h5")
    )
    TARGET_IMAGE_SIZE = (32, 32)
    EXPECTED_CHANNELS = 3
    CLASS_NAMES = CIFAR10_CLASSES

    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 5 * 1024 * 1024))
    MAX_IMAGE_PIXELS = 25_000_000  # Prevent decompression bomb attacks

    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
    LOG_DIR = str(BASE_DIR / os.environ.get("LOG_DIR", "logs"))


class DevelopmentConfig(BaseConfig):
    """Local development configuration."""

    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"


class ProductionConfig(BaseConfig):
    """Production deployment configuration."""

    DEBUG = False
    TESTING = False


class TestingConfig(BaseConfig):
    """Automated test suite configuration."""

    TESTING = True
    DEBUG = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(env_name: str | None = None) -> type[BaseConfig]:
    """Return the configuration class for the requested environment name."""
    selected = (env_name or os.environ.get("FLASK_ENV", "production")).lower()
    return CONFIG_MAP.get(selected, ProductionConfig)
