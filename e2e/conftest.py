"""Starts a real uvicorn process on a free port; tests talk to it over HTTP or through a browser."""

import io
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
from PIL import Image
from playwright.sync_api import ViewportSize

FIXTURES = Path(__file__).parent / "fixtures"

# Prüffälle of F3 (long captions).
TEXT_150 = (
    "WENN DER KAFFEE KALT IST UND DAS MEETING SCHON WIEDER LANGER DAUERT ALS GEPLANT "
    "DANN HILFT NUR NOCH EIN GUTES MEME FUER DEN GANZEN REST VOM TAG OK MAL"
)
WORD_60 = "DONAUDAMPFSCHIFFFAHRTSGESELLSCHAFTSKAPITAENSMUETZENHALTERUNG"

# The page shows a meme at most 640 px wide. At 800 × 1000 px the form and a square meme fit
# without scrolling; videos get the same size instead of Playwright's default 800 × 450.
VIEWPORT: ViewportSize = {"width": 800, "height": 1000}


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="session")
def base_url() -> Iterator[str]:
    """Also pytest-playwright's base URL, so `page.goto("/")` opens this server."""
    port = free_port()
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "meme_generator.app:app", "--port", str(port)]
    )
    url = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + 15
        while True:
            try:
                if httpx.get(f"{url}/health").status_code == 200:
                    break
            except httpx.TransportError:
                pass
            if server.poll() is not None or time.monotonic() > deadline:
                raise RuntimeError("server did not start")
            time.sleep(0.1)
        yield url
    finally:
        server.terminate()
        server.wait(timeout=10)


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    """pytest-playwright's browser context options, with our viewport and video size."""
    return {**browser_context_args, "viewport": VIEWPORT, "record_video_size": VIEWPORT}


@pytest.fixture(scope="session")
def client(base_url: str) -> Iterator[httpx.Client]:
    with httpx.Client(base_url=base_url, timeout=30) as http:
        yield http


@pytest.fixture
def jpeg_path() -> Path:
    return FIXTURES / "gradient-800x600.jpg"


@pytest.fixture
def jpeg(jpeg_path: Path) -> bytes:
    return jpeg_path.read_bytes()


def jpeg_of(width: int, height: int) -> bytes:
    """A plain JPEG made with Pillow."""
    out = io.BytesIO()
    Image.new("RGB", (width, height), (60, 120, 160)).save(out, format="JPEG", quality=95)
    return out.getvalue()


@pytest.fixture
def text_150() -> str:
    assert len(TEXT_150) == 150
    return TEXT_150


@pytest.fixture
def word_60() -> str:
    assert len(WORD_60) == 60
    return WORD_60
