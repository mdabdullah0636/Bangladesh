"""FastAPI application factory."""

from pathlib import Path
from typing import Any

from bangladesh_data import DatasetNotFoundError, DatasetValidationError, JsonObject
from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse

from .services import DataService


def _envelope(data: Any, meta: JsonObject | None = None) -> dict[str, Any]:
    return {"data": data, "meta": meta or {}}


def _error(code: str, message: str, status_code: int) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
    )


def create_app(data_dir: str | Path | None = None) -> FastAPI:
    service = DataService(data_dir=data_dir)

    def domain_response(
        kind: str,
        *,
        parent_id: str | None,
        status: str | None,
        lang: str,
        limit: int,
        offset: int,
    ) -> dict[str, Any]:
        if kind not in service.domain_kinds():
            raise DatasetNotFoundError(kind)
        records, total = service.domain(
            kind,
            parent_id=parent_id,
            status=status,
            lang=lang,
            limit=limit,
            offset=offset,
        )
        return _envelope(
            records,
            {
                "kind": kind,
                "count": len(records),
                "total": total,
                "limit": limit,
                "offset": offset,
            },
        )

    app = FastAPI(
        title="Bangladesh API",
        description="Bilingual Bangladesh reference data API scaffold.",
        version="0.1.0",
    )

    @app.exception_handler(DatasetNotFoundError)
    async def dataset_not_found(request: Request, exc: DatasetNotFoundError) -> JSONResponse:
        return _error("dataset_not_found", str(exc), 404)

    @app.exception_handler(DatasetValidationError)
    async def dataset_invalid(request: Request, exc: DatasetValidationError) -> JSONResponse:
        return _error("dataset_invalid", str(exc), 422)

    @app.exception_handler(ValueError)
    async def bad_request(request: Request, exc: ValueError) -> JSONResponse:
        return _error("bad_request", str(exc), 400)

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/v1/country", tags=["country"])
    def country(language: str = "bn-BD") -> dict[str, Any]:
        return _envelope(service.country(language=language), {"count": 1})

    @app.get("/v1/datasets", tags=["datasets"])
    def datasets() -> dict[str, Any]:
        items = service.datasets()
        return _envelope(items, {"count": len(items)})

    @app.get("/v1/datasets/{dataset_id}", tags=["datasets"])
    def dataset(dataset_id: str) -> dict[str, Any]:
        payload = service.get_dataset(dataset_id)
        return _envelope(payload, {"dataset_id": dataset_id})

    @app.get("/v1/datasets/{dataset_id}/records", tags=["datasets"])
    def dataset_records(
        dataset_id: str,
        lang: str = "en",
        limit: int = Query(100, ge=1, le=1000),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        records, total = service.records(
            dataset_id, lang=lang, limit=limit, offset=offset
        )
        return _envelope(
            records,
            {
                "dataset_id": dataset_id,
                "count": len(records),
                "total": total,
                "limit": limit,
                "offset": offset,
            },
        )

    @app.get("/v1/geography/{kind}", tags=["geography"])
    def geography(
        kind: str,
        parent_id: str | None = None,
        lang: str = "en",
        limit: int = Query(100, ge=1, le=1000),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        if kind not in service.geography_kinds():
            raise DatasetNotFoundError(kind)
        records, total = service.geography(
            kind, parent_id=parent_id, lang=lang, limit=limit, offset=offset
        )
        return _envelope(
            records,
            {"kind": kind, "count": len(records), "total": total, "limit": limit, "offset": offset},
        )

    @app.get("/v1/postal/codes", tags=["postal"])
    def postal_codes(
        lang: str = "en",
        limit: int = Query(100, ge=1, le=1000),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        records, total = service.postal_codes(lang=lang, limit=limit, offset=offset)
        return _envelope(
            records,
            {"count": len(records), "total": total, "limit": limit, "offset": offset},
        )

    @app.get("/v1/search", tags=["search"])
    def search(
        q: str,
        dataset_id: str | None = None,
        lang: str = "en",
        limit: int = Query(20, ge=1, le=200),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        records, total = service.search(
            q, dataset_id=dataset_id, lang=lang, limit=limit, offset=offset
        )
        return _envelope(
            records,
            {"query": q, "count": len(records), "total": total, "limit": limit, "offset": offset},
        )

    @app.get("/v1/education/institutions", tags=["education"])
    def education_institutions(
        parent_id: str | None = None,
        status: str | None = None,
        lang: str = "en",
        limit: int = Query(100, ge=1, le=1000),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        return domain_response(
            "education/institutions",
            parent_id=parent_id,
            status=status,
            lang=lang,
            limit=limit,
            offset=offset,
        )

    @app.get("/v1/healthcare/facilities", tags=["healthcare"])
    def healthcare_facilities(
        parent_id: str | None = None,
        status: str | None = None,
        lang: str = "en",
        limit: int = Query(100, ge=1, le=1000),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        return domain_response(
            "healthcare/facilities",
            parent_id=parent_id,
            status=status,
            lang=lang,
            limit=limit,
            offset=offset,
        )

    @app.get("/v1/government/organizations", tags=["government"])
    def government_organizations(
        parent_id: str | None = None,
        status: str | None = None,
        lang: str = "en",
        limit: int = Query(100, ge=1, le=1000),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        return domain_response(
            "government/organizations",
            parent_id=parent_id,
            status=status,
            lang=lang,
            limit=limit,
            offset=offset,
        )

    @app.get("/v1/transport/stops", tags=["transport"])
    def transport_stops(
        parent_id: str | None = None,
        status: str | None = None,
        lang: str = "en",
        limit: int = Query(100, ge=1, le=1000),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        return domain_response(
            "transport/stops",
            parent_id=parent_id,
            status=status,
            lang=lang,
            limit=limit,
            offset=offset,
        )

    @app.get("/v1/transport/routes", tags=["transport"])
    def transport_routes(
        parent_id: str | None = None,
        status: str | None = None,
        lang: str = "en",
        limit: int = Query(100, ge=1, le=1000),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        return domain_response(
            "transport/routes",
            parent_id=parent_id,
            status=status,
            lang=lang,
            limit=limit,
            offset=offset,
        )

    @app.get("/v1/address/records", tags=["address"])
    def address_records(
        parent_id: str | None = None,
        status: str | None = None,
        lang: str = "en",
        limit: int = Query(100, ge=1, le=1000),
        offset: int = Query(0, ge=0),
    ) -> dict[str, Any]:
        return domain_response(
            "address/records",
            parent_id=parent_id,
            status=status,
            lang=lang,
            limit=limit,
            offset=offset,
        )

    return app


app = create_app()
