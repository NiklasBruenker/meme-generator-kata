"""Long captions over HTTP: wrapped and shrunk, or 422 if they cannot fit."""

import io
from typing import cast

import httpx
from PIL import Image, ImageChops

from conftest import jpeg_of
from test_walking_skeleton import JPEG_NOISE, band_changed


def columns_changed(before: Image.Image, after: Image.Image, left: int, right: int) -> bool:
    box = (left, 0, right, before.height)
    diff = ImageChops.difference(before.convert("L").crop(box), after.convert("L").crop(box))
    _, strongest = cast(tuple[int, int], diff.getextrema())
    return strongest > JPEG_NOISE


def post_meme(client: httpx.Client, image: bytes, **captions: str) -> httpx.Response:
    return client.post("/memes", files={"image": ("a.jpg", image, "image/jpeg")}, data=captions)


def test_150_characters_stay_inside_400x400(client: httpx.Client, text_150: str) -> None:
    source_bytes = jpeg_of(400, 400)
    response = post_meme(client, source_bytes, top_text=text_150)
    assert response.status_code == 200
    meme = Image.open(io.BytesIO(response.content))
    source = Image.open(io.BytesIO(source_bytes))
    margin = max(4, 400 // 40)
    assert band_changed(source, meme, 0, 100)
    assert not columns_changed(source, meme, 0, 15)
    assert not columns_changed(source, meme, 385, 400)
    assert not band_changed(source, meme, 100 + margin + 20, 400)


def test_word_of_60_characters_stays_inside_the_fixture(
    client: httpx.Client, jpeg: bytes, word_60: str
) -> None:
    response = post_meme(client, jpeg, bottom_text=word_60)
    assert response.status_code == 200
    meme = Image.open(io.BytesIO(response.content))
    source = Image.open(io.BytesIO(jpeg))
    assert band_changed(source, meme, source.height * 3 // 4, source.height)
    assert not columns_changed(source, meme, 0, 30)
    assert not columns_changed(source, meme, 770, 800)


def test_caption_that_cannot_fit_is_422(client: httpx.Client, text_150: str) -> None:
    response = post_meme(client, jpeg_of(300, 120), top_text=text_150)
    assert response.status_code == 422
    assert response.json()["error"] == "caption_too_long"
