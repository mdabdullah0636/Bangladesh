"""Base provider protocol."""

from typing import Any, Protocol


class Provider(Protocol):
    name: str

    def get(self, path: str) -> Any: ...
