"""The Anton font, loaded once per size."""

from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

FONT_PATH = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton-Regular.ttf"


@lru_cache(maxsize=64)
def font(size: int) -> ImageFont.FreeTypeFont:
    """Anton at `size` px; the cache is bounded because image sizes are not."""
    return ImageFont.truetype(FONT_PATH, size)
