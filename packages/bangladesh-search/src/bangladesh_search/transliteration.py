"""Approximate Bengali-to-Latin transliteration for search recall."""

from __future__ import annotations

_BENGALI_TO_LATIN = {
    "অ": "a", "আ": "aa", "ই": "i", "ঈ": "ii", "উ": "u", "ঊ": "uu",
    "ঋ": "ri", "এ": "e", "ঐ": "oi", "ও": "o", "ঔ": "ou",
    "ক": "k", "খ": "kh", "গ": "g", "ঘ": "gh", "ঙ": "ng",
    "চ": "ch", "ছ": "chh", "জ": "j", "ঝ": "jh", "ঞ": "n",
    "ট": "t", "ঠ": "th", "ড": "d", "ঢ": "dh", "ণ": "n",
    "ত": "t", "থ": "th", "দ": "d", "ধ": "dh", "ন": "n",
    "প": "p", "ফ": "ph", "ব": "b", "ভ": "bh", "ম": "m",
    "য": "y", "র": "r", "ল": "l", "শ": "sh", "ষ": "sh", "স": "s", "হ": "h",
    "ড়": "r", "ঢ়": "rh", "য়": "y", "ৎ": "t",
    "া": "a", "ি": "i", "ী": "ii", "ু": "u", "ূ": "uu", "ৃ": "ri", "ৄ": "rii",
    "ে": "e", "ৈ": "ai", "ো": "o", "ৌ": "ou", "্": "", "ং": "ng", "ঃ": "", "ঁ": "n",
    "০": "0", "১": "1", "২": "2", "৩": "3", "৪": "4",
    "৫": "5", "৬": "6", "৭": "7", "৮": "8", "৯": "9",
}


def is_bengali(value: str) -> bool:
    return any("\u0980" <= char <= "\u09ff" for char in value)


def transliterate(value: str) -> str:
    """Return a lowercase Latin approximation for Bengali text.

    The mapping is intentionally approximate and exists only to improve
    cross-script recall; it is not a linguistic transliteration standard.
    """
    if not is_bengali(value):
        return ""
    return "".join(_BENGALI_TO_LATIN.get(char, "") for char in value)
