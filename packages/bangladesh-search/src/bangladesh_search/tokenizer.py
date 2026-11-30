"""Unicode-aware tokenization primitives."""

from __future__ import annotations

import re
import unicodedata

_WORD_RE = re.compile(r"\w+", re.UNICODE)


def normalize_text(value: str) -> str:
    """Return NFC-normalized, case-folded text."""
    return unicodedata.normalize("NFC", value).casefold()


def normalize_query(value: str) -> str:
    return normalize_text(value).strip()


def tokenize(value: str) -> list[str]:
    """Split text into lowercase Unicode word tokens."""
    return _WORD_RE.findall(normalize_text(value))


def terms(value: str) -> set[str]:
    """Return normalized tokens plus transliterated variants when available."""
    from .transliteration import transliterate

    result: set[str] = set()
    for token in tokenize(value):
        result.add(token)
        variant = transliterate(token)
        if variant:
            result.add(variant)
    return result
