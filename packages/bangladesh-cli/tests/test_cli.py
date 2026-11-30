import json
from pathlib import Path

import pytest
from bangladesh_cli.app import app
from typer.testing import CliRunner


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


def test_info_command():
    result = CliRunner().invoke(app, ["info"])
    assert result.exit_code == 0
    assert "Bangladesh" in result.stdout


def test_data_list_with_data_dir(data_dir: Path):
    result = CliRunner().invoke(app, ["data", "list", "--data-dir", str(data_dir)])
    assert result.exit_code == 0
    assert "bd.geography.divisions" in result.stdout
    assert "unverified" in result.stdout


def test_data_records_table(data_dir: Path):
    result = CliRunner().invoke(
        app,
        [
            "data",
            "records",
            "bd.geography.divisions",
            "--data-dir",
            str(data_dir),
            "--format",
            "table",
        ],
    )
    assert result.exit_code == 0
    assert "BD-ADM-DIV-DHA" in result.stdout
    assert "Dhaka" in result.stdout


def test_data_export_csv(data_dir: Path, tmp_path: Path):
    output = tmp_path / "divisions.csv"
    result = CliRunner().invoke(
        app,
        [
            "data",
            "export",
            "bd.geography.divisions",
            "--data-dir",
            str(data_dir),
            "--format",
            "csv",
            "--output",
            str(output),
        ],
    )
    assert result.exit_code == 0
    assert output.exists()
    assert "BD-ADM-DIV-DHA" in output.read_text(encoding="utf-8")


def test_search_records(data_dir: Path):
    result = CliRunner().invoke(
        app, ["search", "Dhaka", "--data-dir", str(data_dir), "--records"]
    )
    assert result.exit_code == 0
    assert "bd.geography.divisions" in result.stdout
    assert "BD-ADM-DIV-DHA" in result.stdout
