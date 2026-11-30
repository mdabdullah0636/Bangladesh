"""Synchronous Bangladesh API client."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx
from bangladesh_data import BangladeshData

from .config import SDKConfig
from .exceptions import OfflineModeError
from .resources.address import AddressResource
from .resources.country import CountryResource
from .resources.data import DataResource
from .resources.education import EducationResource
from .resources.geography import GeographyResource
from .resources.government import GovernmentResource
from .resources.healthcare import HealthcareResource
from .resources.postal import PostalResource
from .resources.search import SearchResource
from .resources.transport import TransportResource


class Bangladesh:
    """Entry point for offline data and configured online API access."""

    def __init__(
        self,
        *,
        base_url: str | None = None,
        language: str = "bn-BD",
        offline: bool = True,
        timeout: float = 10.0,
        data_dir: str | Path | None = None,
        api_key: str | None = None,
    ) -> None:
        self.config = SDKConfig(
            base_url=base_url,
            language=language,
            offline=offline,
            timeout=timeout,
            data_dir=str(data_dir) if data_dir else None,
            api_key=api_key,
        )
        self._data = (
            BangladeshData(
                language=language,
                data_dir=str(data_dir) if data_dir else None,
            )
            if offline
            else None
        )
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self._http = (
            httpx.Client(
                base_url=base_url or "", timeout=timeout, headers=headers
            )
            if not offline
            else None
        )
        self.country = CountryResource(self)
        self.geo = GeographyResource(self)
        self.data = DataResource(self)
        self.address = AddressResource(
            self,
            dataset_ids=("bd.address.records", "bd.address.localities"),
            path="/v1/address",
        )
        self.postal = PostalResource(
            self,
            dataset_ids=("bd.postal.codes", "bd.postal.offices"),
            path="/v1/postal-codes",
        )
        self.government = GovernmentResource(
            self,
            dataset_ids=("bd.government.organizations", "bd.government.institutions"),
            path="/v1/government/organizations",
        )
        self.education = EducationResource(
            self,
            dataset_ids=("bd.education.institutions", "bd.education.schools"),
            path="/v1/education/institutions",
        )
        self.healthcare = HealthcareResource(
            self,
            dataset_ids=("bd.healthcare.facilities", "bd.healthcare.hospitals"),
            path="/v1/health/facilities",
        )
        self.transport = TransportResource(
            self,
            dataset_ids=("bd.transport.stations", "bd.transport.routes", "bd.transport.ports"),
            path="/v1/transport",
        )
        self.search = SearchResource(self)

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        if self.config.offline:
            raise OfflineModeError("Network requests are disabled in offline mode")
        assert self._http is not None
        response = self._http.get(
            path,
            params=params,
            headers={"Accept-Language": self.config.language},
        )
        response.raise_for_status()
        return response.json()

    def close(self) -> None:
        if self._http is not None:
            self._http.close()

    def __enter__(self) -> Bangladesh:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()
