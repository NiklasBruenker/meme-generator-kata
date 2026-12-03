import time

from meme_generator.fitting import (
    block_height,
    fit_text,
    line_spacing,
    max_block_height,
    max_line_width,
    min_font_size,
    stroke_width,
    wrap,
)
from meme_generator.fonts import font


def line_width(line: str, size: int) -> int:
    x0, _, x1, _ = font(size).getbbox(line, stroke_width=stroke_width(size))
    return int(x1 - x0)


def height_of(lines: tuple[str, ...], size: int) -> int:
    return block_height(lines, font(size), stroke_width(size), line_spacing(size))


def test_short_text_starts_at_a_tenth_of_the_height() -> None:
    small = fit_text("hello", 400, 400)
    large = fit_text("hello", 1000, 1000)
    assert small is not None and large is not None
    assert small.size == 40
    assert large.size == 100
    assert small.lines == ("HELLO",)


def test_min_font_size_is_a_thirtieth_but_at_least_14() -> None:
    assert min_font_size(300) == 14
    assert min_font_size(400) == 14
    assert min_font_size(900) == 30
    assert min_font_size(1600) == 53


def test_long_text_wraps_at_word_boundaries_within_90_percent(text_150: str) -> None:
    fitted = fit_text(text_150, 400, 400)
    assert fitted is not None
    assert len(fitted.lines) > 1
    assert all(line_width(line, fitted.size) <= max_line_width(400) for line in fitted.lines)
    words = set(text_150.upper().split())
    assert all(word in words for line in fitted.lines for word in line.split())


def test_long_text_shrinks_only_as_far_as_needed(text_150: str) -> None:
    fitted = fit_text(text_150, 400, 400)
    assert fitted is not None
    assert 14 <= fitted.size < 40
    assert height_of(fitted.lines, fitted.size) <= max_block_height(400)
    bigger = fitted.size + 1
    lines = wrap(
        text_150.upper(), font(bigger), stroke_width(bigger), max_line_width(400), break_words=False
    )
    assert lines is None or height_of(tuple(lines), bigger) > max_block_height(400)


def test_text_that_does_not_fit_at_the_minimum_is_none(text_150: str) -> None:
    assert fit_text(text_150, 300, 120) is None


def test_overlong_word_is_split_without_losing_characters(word_60: str) -> None:
    fitted = fit_text(word_60, 400, 400)
    assert fitted is not None
    assert "".join(fitted.lines) == word_60.upper()
    assert all(line_width(line, fitted.size) <= max_line_width(400) for line in fitted.lines)
    assert height_of(fitted.lines, fitted.size) <= max_block_height(400)


def test_no_word_is_lost(text_150: str) -> None:
    fitted = fit_text(text_150, 400, 400)
    assert fitted is not None
    assert " ".join(fitted.lines).split() == text_150.upper().split()


def test_word_is_shrunk_rather_than_split_when_possible() -> None:
    fitted = fit_text("SUPERCALIFRAGILISTIC", 400, 400)
    assert fitted is not None
    assert fitted.lines == ("SUPERCALIFRAGILISTIC",)


def test_fitting_large_images_is_fast(text_150: str) -> None:
    start = time.perf_counter()
    assert fit_text(text_150 * 2, 1600, 1600) is not None
    assert time.perf_counter() - start < 3
    start = time.perf_counter()
    assert fit_text(" ".join([text_150] * 6), 1600, 1600) is None
    assert time.perf_counter() - start < 3


def test_long_word_without_spaces_is_rejected_fast() -> None:
    for length in (3_000, 30_000):
        start = time.perf_counter()
        assert fit_text("A" * length, 400, 400) is None
        assert time.perf_counter() - start < 3
