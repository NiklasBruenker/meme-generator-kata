"""Shared captions for the unit tests."""

import pytest

TEXT_150 = (
    "WENN DER KAFFEE KALT IST UND DAS MEETING SCHON WIEDER LANGER DAUERT ALS GEPLANT "
    "DANN HILFT NUR NOCH EIN GUTES MEME FUER DEN GANZEN REST VOM TAG OK MAL"
)
WORD_60 = "DONAUDAMPFSCHIFFFAHRTSGESELLSCHAFTSKAPITAENSMUETZENHALTERUNG"


@pytest.fixture
def text_150() -> str:
    """A Caption of 150 characters, the first Prüffall of F3."""
    assert len(TEXT_150) == 150
    return TEXT_150


@pytest.fixture
def word_60() -> str:
    """A single word of 60 characters, the second Prüffall of F3."""
    assert len(WORD_60) == 60
    return WORD_60
