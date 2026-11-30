"""Asynchronous Bangladesh API client."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx
from bangladesh_data import BangladeshData

from .config import SDKConfig
from .exceptions import OfflineModeError
from .resources.async_base import AsyncDomainResource
from .resources.async_impl import (
    AsyncCountryResource,
    AsyncDataResource,
    AsyncGeographyResource,
    AsyncPostalResource,
    AsyncSearchResource,
)


class AsyncBangladesh:
    """Asynchronous offline/online client with domain resources."""

    def __init__(
        self,
        *,
        base_url: str | None = None,
        language: str = "bn-BD",
        offline: bool | None = None,
        timeout: float = 10.0,
        data_dir: str | Path | None = None,
        api_key: str | None = None,
    ) -> None:
        if offline is None:
            offline = base_url is None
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
            httpx.AsyncClient(
                base_url=base_url or "", timeout=timeout, headers=headers
            )
            if not offline
            else None
        )
        self.country = AsyncCountryResource(self)
        self.geo = AsyncGeographyResource(self)
        self.data = AsyncDataResource(self)
        self.address = AsyncDomainResource(
            self,
            dataset_ids=("bd.address.records", "bd.address.localities"),
            path="/v1/address",
        )
        self.postal = AsyncPostalResource(self)
        self.government = AsyncDomainResource(
            self,
            dataset_ids=("bd.government.organizations", "bd.government.institutions"),
            path="/v1/government/organizations",
        )
        self.education = AsyncDomainResource(
            self,
            dataset_ids=("bd.education.institutions", "bd.education.schools"),
            path="/v1/education/institutions",
        )
        self.healthcare = AsyncDomainResource(
            self,
            dataset_ids=("bd.healthcare.facilities", "bd.healthcare.hospitals"),
            path="/v1/health/facilities",
        )
        self.transport = AsyncDomainResource(
            self,
            dataset_ids=("bd.transport.stations", "bd.transport.routes", "bd.transport.ports"),
            path="/v1/transport",
        )
        self.search = AsyncSearchResource(self)

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        if self.config.offline:
            raise OfflineModeError("Network requests are disabled in offline mode")
        assert self._http is not None
        response = await self._http.get(
            path,
            params=params,
            headers={"Accept-Language": self.config.language},
        )
        response.raise_for_status()
        return response.json()

    async def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Generic GET helper retained for API compatibility."""
        return await self._get(path, params=params)

    async def aclose(self) -> None:
        if self._http is not None:
            await self._http.aclose()

    async def __aenter__(self) -> AsyncBangladesh:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.aclose()
