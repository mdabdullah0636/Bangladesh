import json

import pytest
from bangladesh_catalog import build_catalog
from bangladesh_catalog.exceptions import CatalogValidationError


def _write_dataset(root, records):
    dataset_dir = root / "geography" / "admin"
    dataset_dir.mkdir(parents=True)
    (dataset_dir / "dataset.json").write_text(
        json.dumps(
            {
                "id": "bd.geography.admin",
                "name": {"en": "Administrative geography", "bn": "প্রশাসনিক ভূগোল"},
                "domain": "geography",
                "version": "0.1.0",
                "status": "unverified",
                "provenance": {"source": "catalog-test-fixture"},
                "license": {"name": "MIT", "redistribution": "allowed"},
                "schema": "urn:bangladesh:schema:administrative-record:1.0.0",
                "data": "data.json",
            }
        ),
        encoding="utf-8",
    )
    (dataset_dir / "data.json").write_text(json.dumps(records), encoding="utf-8")


def _record(record_id, record_type, code, level, parent_id, name):
    return {
        "id": record_id,
        "type": record_type,
        "code": code,
        "level": level,
        "name": name,
        "parent_id": parent_id,
        "provenance": {"source": "catalog-test-fixture"},
        "metadata": {
            "schema_version": "1.0.0",
            "dataset_version": "0.1.0",
            "status": "unverified",
        },
    }


def test_build_catalog_exports_manifest_index_and_data(tmp_path):
    source = tmp_path / "datasets"
    _write_dataset(
        source,
        [
            _record(
                "BD-ADM-DIV-DHA",
                "division",
                "10",
                1,
                "BD",
                {"bn": "ঢাকা", "en": "Dhaka"},
            ),
            _record(
                "BD-ADM-DIS-DHA",
                "district",
                "10-01",
                2,
                "BD-ADM-DIV-DHA",
                {"bn": "ঢাকা", "en": "Dhaka"},
            ),
        ],
    )
    output = tmp_path / "catalog"
    catalog = build_catalog(source, output)

    assert catalog["dataset_count"] == 1
    assert catalog["record_count"] == 2
    assert catalog["issue_count"] == 0
    assert (output / "catalog.json").exists()
    assert (output / "index.json").exists()
    assert (output / "manifest.json").exists()
    assert (output / "data" / "bd.geography.admin.json").exists()

    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["manifest_version"] == "2.0.0"
    assert manifest["datasets"][0]["id"] == "bd.geography.admin"
    assert manifest["datasets"][0]["path"] == "data/bd.geography.admin.json"

    index = json.loads((output / "index.json").read_text(encoding="utf-8"))
    assert index["record_count"] == 2
    assert {record["name_bn"] for record in index["records"]} == {"ঢাকা"}


def test_build_catalog_reports_invalid_records_and_strict_fails(tmp_path):
    source = tmp_path / "datasets"
    _write_dataset(source, [{"id": "bad", "type": "division"}])
    output = tmp_path / "catalog"
    catalog = build_catalog(source, output)
    assert catalog["issue_count"] > 0
    assert any(issue["severity"] == "error" for issue in catalog["issues"])
    with pytest.raises(CatalogValidationError):
        build_catalog(source, tmp_path / "strict", strict=True)
