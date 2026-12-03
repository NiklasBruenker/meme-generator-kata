import pytest
from PIL import Image, ImageChops

from meme_generator.fitting import CaptionTooLong, fit_text
from meme_generator.rendering import render_caption


def changed_rows(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox[1], bbox[3]


def test_top_text_only_changes_top_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, "hello", None))
    assert top < 20
    assert bottom < source.height // 4 + 10


def test_bottom_text_only_changes_bottom_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, "hello"))
    assert top > source.height * 3 // 4 - 10
    assert bottom > source.height - 20


def test_render_does_not_modify_source() -> None:
    source = Image.new("RGB", (200, 100), "black")
    render_caption(source, "x", None)
    assert source.getbbox() is None or source.getextrema() == ((0, 0), (0, 0), (0, 0))


def changed_box(before: Image.Image, after: Image.Image) -> tuple[int, int, int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox


def test_top_and_bottom_are_fitted_independently(text_150: str) -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    top_fit = fit_text(text_150, 400, 400)
    bottom_fit = fit_text("hello", 400, 400)
    assert top_fit is not None and bottom_fit is not None
    assert bottom_fit.size == 40
    assert top_fit.size < 40
    meme = render_caption(source, text_150, "hello")
    bottom_only = render_caption(source, None, "hello")
    lower = (0, 200, 400, 400)
    assert ImageChops.difference(meme.crop(lower), bottom_only.crop(lower)).getbbox() is None


def test_long_top_text_stays_inside_width_and_top_quarter(text_150: str) -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    left, top, right, bottom = changed_box(source, render_caption(source, text_150, None))
    margin = max(4, 400 // 40)
    assert left >= 20 - 1
    assert right <= 380 + 1
    assert top >= 0
    assert bottom <= 100 + margin + 1


def test_long_bottom_text_stays_inside_bottom_quarter(text_150: str) -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    _, top, _, bottom = changed_box(source, render_caption(source, None, text_150))
    margin = max(4, 400 // 40)
    assert top >= 400 - 100 - margin - 1
    assert bottom <= 400


def test_caption_too_long_is_raised_before_drawing(text_150: str) -> None:
    source = Image.new("RGB", (300, 120), (60, 120, 160))
    with pytest.raises(CaptionTooLong) as top_only:
        render_caption(source, text_150, None)
    assert top_only.value.parts == ("top",)
    with pytest.raises(CaptionTooLong) as both:
        render_caption(source, text_150, text_150)
    assert both.value.parts == ("top", "bottom")
    with pytest.raises(CaptionTooLong) as bottom_only:
        render_caption(source, "hi", text_150)
    assert bottom_only.value.parts == ("bottom",)
    assert source.getcolors() == [(300 * 120, (60, 120, 160))]
