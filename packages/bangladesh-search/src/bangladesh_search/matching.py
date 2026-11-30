"""Field-weighted record matching for search."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from .tokenizer import normalize_query, terms

DEFAULT_FIELDS: tuple[str, ...] = ("id", "name", "name_bn", "name_en")


def _flatten(value: Any) -> str:
    if isinstance(value, dict):
        return " ".join(_flatten(item) for item in value.values())
    if isinstance(value, (list, tuple)):
        return " ".join(_flatten(item) for item in value)
    return str(value)


def _field_text(record: dict[str, Any], field: str) -> str:
    return normalize_query(_flatten(record.get(field, "")))


def _field_weight(field: str) -> float:
    if "name" in field:
        return 3.0
    if field in {"id", "code"}:
        return 2.0
    return 1.0


def _term_score(query_terms: set[str], field_terms: set[str]) -> float:
    if not query_terms or not field_terms:
        return 0.0
    score = 0.0
    for query_term in query_terms:
        if query_term in field_terms:
            score += 40.0
        elif any(
            token.startswith(query_term) or query_term.startswith(token)
            for token in field_terms
        ):
            score += 20.0
        elif any(
            query_term in token or token in query_term for token in field_terms
        ):
            score += 8.0
    return min(score, 100.0)


def score_record(
    record: dict[str, Any],
    query: str,
    *,
    fields: Sequence[str] = DEFAULT_FIELDS,
) -> float:
    """Score a record against a query; higher is better."""
    query_norm = normalize_query(query)
    if not query_norm:
        return 0.0
    query_terms = terms(query)
    total = 0.0
    for field in fields:
        text = _field_text(record, field)
        if not text:
            continue
        weight = _field_weight(field)
        field_terms = terms(text)
        if text == query_norm:
            field_score = 100.0
        elif query_norm in text:
            field_score = 60.0
        else:
            field_score = _term_score(query_terms, field_terms)
        total += field_score * weight
    return total


def matches(record: dict[str, Any], query: str, **kwargs: Any) -> bool:
    return score_record(record, query, **kwargs) > 0
