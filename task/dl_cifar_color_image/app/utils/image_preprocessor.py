"""Image preprocessing pipeline aligned with Colour_Image_classfication.ipynb."""

from __future__ import annotations

import io
import numpy as np
from PIL import Image, ImageOps


class ImagePreprocessor:
    """Transforms raw image bytes into model-ready CIFAR-10 tensors.

    Matches the notebook training and inference pipeline:
    - RGB color space (3 channels)
    - Resize to (32, 32)
    - Normalize pixel intensities to [0.0, 1.0] via division by 255.0
    - Add batch dimension -> shape (1, 32, 32, 3), dtype float32
    """

    def __init__(self, target_size: tuple[int, int] = (32, 32)) -> None:
        self.target_size = target_size

    def preprocess(self, image_bytes: bytes) -> np.ndarray:
        """Decode, orient, resize, and normalize image bytes for CIFAR-10 inference.

        Args:
            image_bytes: Validated raw image bytes.

        Returns:
            NumPy float32 array of shape (1, height, width, 3) scaled to [0.0, 1.0].
        """
        with Image.open(io.BytesIO(image_bytes)) as img:
            oriented = ImageOps.exif_transpose(img)
            rgb_image = self._to_rgb(oriented)
            resized = rgb_image.resize(self.target_size, Image.Resampling.BILINEAR)
            array = np.asarray(resized, dtype=np.float32) / 255.0

        batched = np.expand_dims(array, axis=0)
        return np.ascontiguousarray(batched, dtype=np.float32)

    @staticmethod
    def _to_rgb(image: Image.Image) -> Image.Image:
        """Convert any Pillow image mode (including alpha/palette) cleanly to RGB."""
        if image.mode == "RGB":
            return image

        if image.mode in ("RGBA", "LA") or (
            image.mode == "P" and "transparency" in image.info
        ):
            rgba = image.convert("RGBA")
            background = Image.new("RGB", rgba.size, (255, 255, 255))
            background.paste(rgba, mask=rgba.getchannel("A"))
            return background

        return image.convert("RGB")
