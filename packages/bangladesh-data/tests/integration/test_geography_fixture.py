import json
from pathlib import Path

import pytest
from bangladesh_data import (
    AdministrativeRecord,
    BangladeshData,
    DatasetValidationError,
)


def test_fixture_divisions_load_with_bilingual_names(geography_data_dir: Path):
    bd = BangladeshData(data_dir=geography_data_dir, language="bn-BD")
    divisions = bd.get_divisions()
    assert len(divisions) == 8
    dhaka = next(record for record in divisions if record["id"] == "BD-ADM-DIV-DHA")
    assert dhaka["name"] == {"bn": "ঢাকা", "en": "Dhaka"}
    assert dhaka["metadata"]["status"] == "unverified"


def test_fixture_districts_filter_by_parent_division(geography_data_dir: Path):
    bd = BangladeshData(data_dir=geography_data_dir)
    districts = bd.get_districts("BD-ADM-DIV-DHA")
    assert [record["id"] for record in districts] == ["BD-ADM-DIS-DHA"]
    assert bd.get_districts("BD-ADM-DIV-CTG")[0]["name"]["en"] == "Chattogram"


def test_fixture_dataset_metadata_is_explicit(geography_data_dir: Path):
    bd = BangladeshData(data_dir=geography_data_dir)
    entries = {entry["id"]: entry for entry in bd.datasets()}
    divisions = entries["bd.geography.divisions"]
    assert divisions["status"] == "unverified"
    assert divisions["schema"] == "urn:bangladesh:schema:administrative-record:1.0.0"
    assert divisions["license"]["redistribution"] == "allowed"


def test_export_dataset_supports_json_and_csv(
    geography_data_dir: Path, tmp_path: Path
):
    bd = BangladeshData(data_dir=geography_data_dir)
    json_path = bd.export_dataset(
        "bd.geography.divisions", "json", tmp_path / "divisions.json"
    )
    csv_path = bd.export_dataset(
        "bd.geography.divisions", "csv", tmp_path / "divisions.csv"
    )
    assert len(json.loads(json_path.read_text(encoding="utf-8"))) == 8
    csv_text = csv_path.read_text(encoding="utf-8")
    assert "name.bn" in csv_text.splitlines()[0]
    assert "ঢাকা" in csv_text


def test_export_dataset_supports_yaml_and_geojson(
    geography_data_dir: Path, tmp_path: Path
):
    bd = BangladeshData(data_dir=geography_data_dir)
    yaml_path = bd.export_dataset(
        "bd.geography.divisions", "yaml", tmp_path / "divisions.yaml"
    )
    geojson_path = bd.export_dataset(
        "bd.geography.divisions", "geojson", tmp_path / "divisions.geojson"
    )
    assert "bn: ঢাকা" in yaml_path.read_text(encoding="utf-8")
    payload = json.loads(geojson_path.read_text(encoding="utf-8"))
    assert payload["type"] == "FeatureCollection"
    assert len(payload["features"]) == 8
    assert payload["features"][0]["id"] == "BD-ADM-DIV-DHA"


def test_administrative_record_model_validates_fixture_record(geography_data_dir: Path):
    record = BangladeshData(data_dir=geography_data_dir).get_records(
        "bd.geography.divisions"
    )[0]
    model = AdministrativeRecord.model_validate(record)
    assert model.name.bn == "ঢাকা"
    assert model.metadata.status == "unverified"


def test_schema_validation_rejects_invalid_fixture_record(tmp_path: Path):
    (tmp_path / "manifest.json").write_text(
        json.dumps(
            {
                "manifest_version": "2.0.0",
                "datasets": [
                    {
                        "id": "bd.geography.bad",
                        "path": "bad.json",
                        "schema": "urn:bangladesh:schema:administrative-record:1.0.0",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "bad.json").write_text(
        json.dumps([{"id": "bad", "type": "division"}]), encoding="utf-8"
    )
    with pytest.raises(DatasetValidationError, match="failed schema"):
        BangladeshData(data_dir=tmp_path).get_records("bd.geography.bad")
