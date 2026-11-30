"""Unicode normalization helpers."""

import unicodedata


def normalize_text(value: str) -> str:
    """Return NFC-normalized text without transliterating or translating it."""
    return unicodedata.normalize("NFC", value)
