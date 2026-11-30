import json
from pathlib import Path

import pytest
from bangladesh_api.app import app, create_app
from fastapi.testclient import TestClient


@pytest.fixture()
def data_dir(tmp_path: Path) -> Path:
    geography = tmp_path / "geography"
    geography.mkdir()
    (tmp_path / "manifest.json").write_text(
        json.dumps(
            {
                "manifest_version": "2.0.0",
                "schema": "urn:bangladesh:schema:manifest:1.0.0",
                "datasets": [
                    {
                        "id": "bd.geography.divisions",
                        "path": "geography/divisions.json",
                        "format": "json",
                        "domain": "geography",
                        "version": "0.1.0",
                        "status": "unverified",
                        "schema": "urn:bangladesh:schema:administrative-record:1.0.0",
                        "license": {"name": "MIT", "redistribution": "allowed"},
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (geography / "divisions.json").write_text(
        json.dumps(
            [
                {
                    "id": "BD-ADM-DIV-DHA",
                    "type": "division",
                    "code": "10",
                    "level": 1,
                    "name": {"bn": "ঢাকা", "en": "Dhaka"},
                    "parent_id": "BD",
                    "provenance": {
                        "source": "test-fixture",
                        "source_url": None,
                        "retrieved_at": "2026-01-01T00:00:00Z",
                        "verified_at": None,
                        "license": {"name": "MIT", "redistribution": "allowed"},
                    },
                    "metadata": {
                        "schema_version": "1.0.0",
                        "dataset_version": "0.1.0",
                        "status": "unverified",
                    },
                }
            ]
        ),
        encoding="utf-8",
    )
    return tmp_path


def test_health_endpoint():
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_country_endpoint_returns_bengali():
    response = TestClient(app).get("/v1/country?language=bn-BD")
    assert response.status_code == 200
    assert response.json()["data"]["name"] == "বাংলাদেশ"


def test_datasets_endpoint_lists_fixture(data_dir: Path):
    response = TestClient(create_app(data_dir=data_dir)).get("/v1/datasets")
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["count"] == 1
    assert body["data"][0]["id"] == "bd.geography.divisions"


def test_geography_divisions_endpoint(data_dir: Path):
    response = TestClient(create_app(data_dir=data_dir)).get(
        "/v1/geography/divisions?lang=en"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["total"] == 1
    assert body["data"][0]["display_name"] == "Dhaka"
    assert body["data"][0]["name_bn"] == "ঢাকা"


def test_dataset_records_endpoint(data_dir: Path):
    response = TestClient(create_app(data_dir=data_dir)).get(
        "/v1/datasets/bd.geography.divisions/records?limit=10"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["total"] == 1
    assert body["data"][0]["id"] == "BD-ADM-DIV-DHA"


def test_search_endpoint(data_dir: Path):
    response = TestClient(create_app(data_dir=data_dir)).get("/v1/search?q=Dhaka")
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["total"] == 1
    assert body["data"][0]["dataset_id"] == "bd.geography.divisions"


def test_missing_dataset_returns_error_envelope(data_dir: Path):
    response = TestClient(create_app(data_dir=data_dir)).get(
        "/v1/datasets/bd.missing/records"
    )
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "dataset_not_found"


def test_domain_endpoint_returns_empty_when_dataset_missing(data_dir: Path):
    response = TestClient(create_app(data_dir=data_dir)).get(
        "/v1/education/institutions"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["data"] == []
    assert body["meta"]["kind"] == "education/institutions"
