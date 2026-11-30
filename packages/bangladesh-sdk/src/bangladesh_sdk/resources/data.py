"""Dataset catalog resource."""

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..client import Bangladesh


class DataResource:
    def __init__(self, client: "Bangladesh") -> None:
        self._client = client

    def datasets(self) -> Any:
        if self._client.config.offline:
            assert self._client._data is not None
            return self._client._data.datasets()
        return self._client._get("/v1/datasets")

    def records(self, dataset_id: str) -> Any:
        if self._client.config.offline:
            assert self._client._data is not None
            if not self._client._data.registry.contains(dataset_id):
                return []
            return self._client._data.get_records(dataset_id)
        return self._client._get(f"/v1/datasets/{dataset_id}/records")

    def inspect(self, dataset_id: str) -> Any:
        if self._client.config.offline:
            assert self._client._data is not None
            for entry in self._client._data.datasets():
                if entry.get("id") == dataset_id:
                    return entry
            return None
        return self._client._get(f"/v1/datasets/{dataset_id}")
