"""Country resource."""

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..client import Bangladesh


class CountryResource:
    def __init__(self, client: "Bangladesh") -> None:
        self._client = client

    def get(self) -> Any:
        if self._client.config.offline:
            assert self._client._data is not None
            return self._client._data.country()
        return self._client._get("/v1/country")
