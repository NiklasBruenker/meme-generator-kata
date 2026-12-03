"""The meme page in a real browser (pytest-playwright)."""

from pathlib import Path

from playwright.sync_api import Page, expect

from conftest import jpeg_of


def test_jpeg_with_top_text_shows_meme(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill("hello")
    page.get_by_role("button", name="Create meme").click()

    meme = page.get_by_role("img", name="Meme")
    expect(meme).to_be_visible()
    expect(meme).to_have_js_property("naturalWidth", 800)


def test_caption_too_long_shows_the_message(page: Page, tmp_path: Path, text_150: str) -> None:
    small = tmp_path / "small.jpg"
    small.write_bytes(jpeg_of(300, 120))
    page.goto("/")
    page.get_by_label("Image").set_input_files(small)
    page.get_by_label("Top text").fill(text_150)
    page.get_by_role("button", name="Create meme").click()

    alert = page.get_by_role("alert")
    expect(alert).to_be_visible()
    expect(alert).to_contain_text("Error 422")
    expect(alert).to_contain_text("Top text is too long")
    expect(page.get_by_role("img", name="Meme")).not_to_be_visible()


def test_150_characters_on_400x400_show_meme(page: Page, tmp_path: Path, text_150: str) -> None:
    square = tmp_path / "square.jpg"
    square.write_bytes(jpeg_of(400, 400))
    page.goto("/")
    page.get_by_label("Image").set_input_files(square)
    page.get_by_label("Top text").fill(text_150)
    page.get_by_role("button", name="Create meme").click()

    meme = page.get_by_role("img", name="Meme")
    expect(meme).to_be_visible()
    expect(meme).to_have_js_property("naturalWidth", 400)
