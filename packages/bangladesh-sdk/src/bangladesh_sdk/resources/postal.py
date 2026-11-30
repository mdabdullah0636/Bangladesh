"""Postal resource."""

from __future__ import annotations

from typing import Any

from .base import DomainResource


class PostalResource(DomainResource):
    def lookup(self, postal_code: str) -> Any:
        if self._client.config.offline:
            for record in self._offline_records():
                if postal_code in {
                    str(record.get("id")),
                    str(record.get("code")),
                    str(record.get("postal_code")),
                }:
                    return record
            return None
        return self._client._get(f"/v1/postal-codes/{postal_code}")
