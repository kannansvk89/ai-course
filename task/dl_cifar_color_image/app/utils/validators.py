"""Input file and image validation helpers."""

from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path
from PIL import Image, UnidentifiedImageError
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from app.config import ALLOWED_EXTENSIONS, ALLOWED_PIL_FORMATS


class ImageValidationError(ValueError):
    """Raised when an uploaded image fails security or format validation."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


@dataclass(frozen=True)
class ValidatedUpload:
    """Validated file metadata and raw image bytes."""

    filename: str
    content_bytes: bytes
    image_format: str


def validate_uploaded_image(
    file_storage: FileStorage | None,
    max_size_bytes: int,
    max_image_pixels: int = 25_000_000,
) -> ValidatedUpload:
    """Validate uploaded FileStorage for filename, extension, size, and image integrity.

    Args:
        file_storage: Uploaded Werkzeug FileStorage object.
        max_size_bytes: Maximum allowed payload size in bytes.
        max_image_pixels: Maximum allowed decoded pixel count to guard against bombs.

    Returns:
        ValidatedUpload containing sanitized filename, raw bytes, and detected format.

    Raises:
        ImageValidationError: If any validation rule fails.
    """
    if file_storage is None:
        raise ImageValidationError("No image file provided. Please upload an image.", 400)

    raw_filename = (file_storage.filename or "").strip()
    if not raw_filename:
        raise ImageValidationError("Empty filename. Please select a valid image file.", 400)

    safe_name = secure_filename(raw_filename)
    if not safe_name:
        raise ImageValidationError("Invalid filename.", 400)

    ext = Path(safe_name).suffix.lower().lstrip(".")
    if ext not in ALLOWED_EXTENSIONS:
        supported = ", ".join(sorted(e.upper() for e in ALLOWED_EXTENSIONS))
        raise ImageValidationError(
            f"Unsupported file type '.{ext or 'unknown'}'. Allowed formats: {supported}.",
            400,
        )

    image_bytes = file_storage.read()
    if not image_bytes:
        raise ImageValidationError("Uploaded file is empty.", 400)

    if len(image_bytes) > max_size_bytes:
        max_mb = max_size_bytes / (1024 * 1024)
        raise ImageValidationError(
            f"File exceeds the maximum allowed size of {max_mb:.1f} MB.",
            413,
        )

    previous_limit = Image.MAX_IMAGE_PIXELS
    Image.MAX_IMAGE_PIXELS = max_image_pixels
    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            detected_format = (img.format or "").upper()
            img.verify()

        if detected_format not in ALLOWED_PIL_FORMATS:
            raise ImageValidationError(
                "File content does not match a supported image format (PNG, JPG, JPEG, WEBP).",
                400,
            )

        # Re-open and decode pixel data to catch truncated or corrupted streams
        with Image.open(io.BytesIO(image_bytes)) as img:
            img.load()
            width, height = img.size
            if width <= 0 or height <= 0:
                raise ImageValidationError("Image has invalid dimensions.", 400)
    except ImageValidationError:
        raise
    except Image.DecompressionBombError as exc:
        raise ImageValidationError(
            "Image resolution is too large to process safely.", 400
        ) from exc
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise ImageValidationError(
            "Corrupted or unreadable image file. Please upload a valid PNG, JPG, JPEG, or WEBP image.",
            400,
        ) from exc
    finally:
        Image.MAX_IMAGE_PIXELS = previous_limit

    return ValidatedUpload(
        filename=safe_name,
        content_bytes=image_bytes,
        image_format=detected_format,
    )
