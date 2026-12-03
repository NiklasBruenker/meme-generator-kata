"""Rendering: draw the Caption on one frame."""

from PIL import Image, ImageDraw

from meme_generator.fitting import (
    CaptionTooLong,
    FittedText,
    fit_text,
    initial_font_size,
    line_spacing,
    stroke_width,
)
from meme_generator.fonts import font

FILL = "white"
OUTLINE = "black"


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    font(initial_font_size(1000))


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style.

    Top text and Bottom text are fitted independently. Raises CaptionTooLong before
    drawing if either does not fit.
    """
    width, height = frame.size
    texts = {"top": top_text, "bottom": bottom_text}
    fitted: dict[str, FittedText] = {}
    too_long: list[str] = []
    for part, text in texts.items():
        if not text:
            continue
        result = fit_text(text, width, height)
        if result is None:
            too_long.append(part)
        else:
            fitted[part] = result
    if too_long:
        raise CaptionTooLong(tuple(too_long))

    meme = frame.copy()
    margin = max(4, height // 40)
    draw = ImageDraw.Draw(meme)

    def write(xy: tuple[float, float], text: FittedText, anchor: str) -> None:
        draw.multiline_text(
            xy,
            "\n".join(text.lines),
            anchor=anchor,
            align="center",
            spacing=line_spacing(text.size),
            font=font(text.size),
            fill=FILL,
            stroke_width=stroke_width(text.size),
            stroke_fill=OUTLINE,
        )

    if "top" in fitted:
        write((width / 2, margin), fitted["top"], "ma")
    if "bottom" in fitted:
        write((width / 2, height - margin), fitted["bottom"], "md")
    return meme
