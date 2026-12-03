import io
from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from meme_generator.app import create_app


@pytest.fixture
def client() -> Iterator[httpx.Client]:
    with TestClient(create_app()) as test_client:
        yield test_client


def jpeg_bytes(width: int = 200, height: int = 100) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (width, height), "teal").save(out, format="JPEG")
    return out.getvalue()


def test_health(client: httpx.Client) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_root_serves_the_meme_page(client: httpx.Client) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "/memes" in response.text


def test_meme_without_caption_is_400(client: httpx.Client) -> None:
    response = client.post("/memes", files={"image": ("a.jpg", jpeg_bytes())})
    assert response.status_code == 400
    assert response.json()["error"] == "caption_missing"


@pytest.fixture
def docs_off_client(monkeypatch: pytest.MonkeyPatch) -> Iterator[httpx.Client]:
    monkeypatch.setenv("MEME_DOCS_ENABLED", "false")
    with TestClient(create_app()) as test_client:
        yield test_client


def test_docs_can_be_disabled(docs_off_client: httpx.Client) -> None:
    assert docs_off_client.get("/docs").status_code == 404
    assert docs_off_client.get("/openapi.json").status_code == 404


def post_meme(client: httpx.Client, image: bytes, **captions: str) -> httpx.Response:
    return client.post("/memes", files={"image": ("a.jpg", image)}, data=captions)


def test_top_text_too_long_is_422(client: httpx.Client, text_150: str) -> None:
    response = post_meme(client, jpeg_bytes(300, 120), top_text=text_150)
    assert response.status_code == 422
    body = response.json()
    assert set(body) == {"error", "message"}
    assert body["error"] == "caption_too_long"
    assert body["message"].startswith("Top text is too long")


def test_bottom_text_too_long_names_bottom_text(client: httpx.Client, text_150: str) -> None:
    response = post_meme(client, jpeg_bytes(300, 120), bottom_text=text_150)
    assert response.status_code == 422
    assert response.json()["error"] == "caption_too_long"
    assert response.json()["message"].startswith("Bottom text is too long")


def test_both_texts_too_long_names_both(client: httpx.Client, text_150: str) -> None:
    response = post_meme(client, jpeg_bytes(300, 120), top_text=text_150, bottom_text=text_150)
    assert response.status_code == 422
    assert response.json()["error"] == "caption_too_long"
    assert response.json()["message"].startswith("Top text and Bottom text are too long")


def test_150_characters_on_400x400_is_a_meme(client: httpx.Client, text_150: str) -> None:
    response = post_meme(client, jpeg_bytes(400, 400), top_text=text_150)
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    assert Image.open(io.BytesIO(response.content)).size == (400, 400)
