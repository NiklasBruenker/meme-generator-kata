"""Caption fitting: font size, outline width, wrapping and shrinking.

Each text starts at a tenth of the image height, wraps at word boundaries to 90 % of the
width and shrinks while its block is taller than a quarter of the image. Below the minimum
size it does not fit. Words wider than a line are split at character boundaries only if
the text does not fit otherwise. No character is ever dropped.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fonts import font

_MEASURE = ImageDraw.Draw(Image.new("L", (1, 1)))


@dataclass(frozen=True)
class FittedText:
    """A text that fits: its font size and its lines, already upper case."""

    size: int
    lines: tuple[str, ...]


class CaptionTooLong(ValueError):
    """One or both texts do not fit, even at the minimum font size."""

    def __init__(self, parts: tuple[str, ...]) -> None:
        super().__init__(f"caption too long: {', '.join(parts)}")
        self.parts = parts


def initial_font_size(image_height: int) -> int:
    return max(14, image_height // 10)


def min_font_size(image_height: int) -> int:
    return max(14, image_height // 30)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


def line_spacing(font_size: int) -> int:
    return max(2, font_size // 10)


def max_line_width(image_width: int) -> int:
    return int(image_width * 0.9)


def max_block_height(image_height: int) -> int:
    return image_height // 4


def _width(text: str, face: ImageFont.FreeTypeFont, stroke: int) -> float:
    x0, _, x1, _ = face.getbbox(text, stroke_width=stroke)
    return x1 - x0


def _fits(text: str, face: ImageFont.FreeTypeFont, stroke: int, max_width: int) -> bool:
    """Whether `text` fits on one line.

    No visible character is narrower than 3 px at the minimum size, so a line holds at
    most one character per 2 px. Longer texts are rejected without measuring them, which
    keeps the cost per check bounded by the line, not by the text.
    """
    return len(text) <= max(1, max_width // 2) and _width(text, face, stroke) <= max_width


def _split_word(
    word: str,
    face: ImageFont.FreeTypeFont,
    stroke: int,
    max_width: int,
    max_pieces: int | None = None,
) -> list[str] | None:
    """Split `word` into the longest pieces that fit.

    None if one character is too wide or more than `max_pieces` pieces would be needed;
    stops as soon as that is clear, so the cost is bounded by the lines, not the word.
    """
    pieces: list[str] = []
    piece = ""
    for char in word:
        if _fits(piece + char, face, stroke, max_width):
            piece += char
        elif not piece:
            return None
        else:
            pieces.append(piece)
            piece = char
            if max_pieces is not None and len(pieces) >= max_pieces:
                return None
    if piece and not _fits(piece, face, stroke, max_width):
        return None
    pieces.append(piece)
    return pieces


def wrap(
    text: str,
    face: ImageFont.FreeTypeFont,
    stroke: int,
    max_width: int,
    *,
    break_words: bool,
    max_lines: int | None = None,
) -> list[str] | None:
    """Greedy wrap at spaces.

    None if a word is wider than a line and may not be split, or if more than `max_lines`
    lines would be needed.
    """
    lines: list[str] = []
    line = ""
    for word in text.split():
        if max_lines is not None and len(lines) > max_lines:
            return None
        candidate = f"{line} {word}" if line else word
        if _fits(candidate, face, stroke, max_width):
            line = candidate
            continue
        if line:
            lines.append(line)
            line = ""
        if _fits(word, face, stroke, max_width):
            line = word
            continue
        if not break_words:
            return None
        free = None if max_lines is None else max_lines - len(lines)
        pieces = _split_word(word, face, stroke, max_width, free)
        if pieces is None:
            return None
        lines.extend(pieces[:-1])
        line = pieces[-1]
    if line:
        lines.append(line)
    if max_lines is not None and len(lines) > max_lines:
        return None
    return lines


def block_height(
    lines: Sequence[str], face: ImageFont.FreeTypeFont, stroke: int, spacing: int
) -> int:
    """Pixels `lines` take below the anchor where `render_caption` draws them.

    Measured from the anchor (top of the ascender), not from the first ink, so the
    drawn block, outline included, ends at most this far below the margin.
    """
    _, _, _, y1 = _MEASURE.multiline_textbbox(
        (0, 0),
        "\n".join(lines),
        font=face,
        anchor="ma",
        align="center",
        spacing=spacing,
        stroke_width=stroke,
    )
    return math.ceil(y1)


def _max_lines(face: ImageFont.FreeTypeFont, stroke: int, spacing: int, max_height: int) -> int:
    """Upper bound for the line count: n lines need at least n - 1 line pitches."""
    one = block_height(["A"], face, stroke, spacing)
    pitch = block_height(["A", "A"], face, stroke, spacing) - one
    return max_height // max(1, pitch) + 1


def _fit_at(text: str, width: int, height: int, size: int, break_words: bool) -> FittedText | None:
    face = font(size)
    stroke = stroke_width(size)
    spacing = line_spacing(size)
    limit = max_block_height(height)
    lines = wrap(
        text,
        face,
        stroke,
        max_line_width(width),
        break_words=break_words,
        max_lines=_max_lines(face, stroke, spacing, limit),
    )
    if not lines:
        return None
    if block_height(lines, face, stroke, spacing) > limit:
        return None
    return FittedText(size, tuple(lines))


def fit_text(text: str, width: int, height: int) -> FittedText | None:
    """The largest size at which `text` fits the image, or None if it does not fit."""
    upper = text.upper()
    fitted = _largest_fit(upper, width, height, break_words=False)
    if fitted is None and _has_overlong_word(upper, width, height):
        fitted = _largest_fit(upper, width, height, break_words=True)
    return fitted


def _largest_fit(text: str, width: int, height: int, *, break_words: bool) -> FittedText | None:
    """Binary search: fitting is (almost) monotonic in the size, so this needs ~7 tries."""
    low, high = min_font_size(height), initial_font_size(height)
    best: FittedText | None = None
    while low <= high:
        size = (low + high) // 2
        fitted = _fit_at(text, width, height, size, break_words)
        if fitted is None:
            high = size - 1
        else:
            best = fitted
            low = size + 1
    return best


def _has_overlong_word(text: str, width: int, height: int) -> bool:
    """Whether a word is wider than a line even at the minimum size; only then split words."""
    size = min_font_size(height)
    face, stroke, limit = font(size), stroke_width(size), max_line_width(width)
    return any(not _fits(word, face, stroke, limit) for word in text.split())
