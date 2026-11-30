"""Geography resource."""

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..client import Bangladesh

_DATASET_PATHS = {
    "divisions": ("bd.geography.divisions", "/v1/divisions"),
    "districts": ("bd.geography.districts", "/v1/districts"),
    "upazilas": ("bd.geography.upazilas", "/v1/upazilas"),
    "unions": ("bd.geography.unions", "/v1/unions"),
}


class GeographyResource:
    def __init__(self, client: "Bangladesh") -> None:
        self._client = client

    def _offline_records(self, kind: str) -> list[dict[str, Any]]:
        dataset_id, _ = _DATASET_PATHS[kind]
        assert self._client._data is not None
        if not self._client._data.registry.contains(dataset_id):
            return []
        return self._client._data.get_records(dataset_id)

    def _records(self, kind: str) -> Any:
        if self._client.config.offline:
            return self._offline_records(kind)
        _, path = _DATASET_PATHS[kind]
        return self._client._get(path)

    @staticmethod
    def _filter(
        records: list[dict[str, Any]], parent: str | None
    ) -> list[dict[str, Any]]:
        if parent is None:
            return records
        return [record for record in records if record.get("parent_id") == parent]

    def divisions(self) -> Any:
        return self._records("divisions")

    def districts(self, division: str | None = None) -> Any:
        if self._client.config.offline:
            return self._filter(self._offline_records("districts"), division)
        params = {"division": division} if division else None
        return self._client._get("/v1/districts", params=params)

    def upazilas(self, district: str | None = None) -> Any:
        if self._client.config.offline:
            return self._filter(self._offline_records("upazilas"), district)
        params = {"district": district} if district else None
        return self._client._get("/v1/upazilas", params=params)

    def unions(self, upazila: str | None = None) -> Any:
        if self._client.config.offline:
            return self._filter(self._offline_records("unions"), upazila)
        params = {"upazila": upazila} if upazila else None
        return self._client._get("/v1/unions", params=params)
