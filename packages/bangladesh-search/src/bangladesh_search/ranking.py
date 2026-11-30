"""Deterministic result ranking."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

ScoredRecord = tuple[dict[str, Any], float, int]


def rank_scored(scored: Sequence[ScoredRecord]) -> list[dict[str, Any]]:
    """Sort scored records by descending score with stable input order."""
    ordered = sorted(scored, key=lambda item: (-item[1], item[2]))
    return [record for record, _score, _index in ordered]


def rank_records(
    records: Sequence[dict[str, Any]], scores: Sequence[float]
) -> list[dict[str, Any]]:
    scored = [(record, score, index) for index, (record, score) in enumerate(zip(records, scores, strict=False))]
    return rank_scored(scored)
