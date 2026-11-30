import json

from bangladesh_catalog import ingest_dataset


def _metadata(dataset_dir, data_name):
    dataset_dir.mkdir(parents=True)
    (dataset_dir / "dataset.json").write_text(
        json.dumps({"id": "bd.test.dataset", "data": data_name}), encoding="utf-8"
    )
    return dataset_dir / "dataset.json"


def test_ingest_csv_records(tmp_path):
    dataset_dir = tmp_path / "csv"
    metadata = _metadata(dataset_dir, "data.csv")
    (dataset_dir / "data.csv").write_text(
        "id,name_en\nBD-1,Dhaka\nBD-2,Chattogram\n", encoding="utf-8"
    )
    dataset = ingest_dataset(metadata)
    assert dataset.records == [
        {"id": "BD-1", "name_en": "Dhaka"},
        {"id": "BD-2", "name_en": "Chattogram"},
    ]


def test_ingest_jsonl_records(tmp_path):
    dataset_dir = tmp_path / "jsonl"
    metadata = _metadata(dataset_dir, "data.jsonl")
    (dataset_dir / "data.jsonl").write_text(
        '{"id": "BD-1"}\n\n{"id": "BD-2"}\n', encoding="utf-8"
    )
    dataset = ingest_dataset(metadata)
    assert dataset.records == [{"id": "BD-1"}, {"id": "BD-2"}]


def test_ingest_geojson_records(tmp_path):
    dataset_dir = tmp_path / "geojson"
    metadata = _metadata(dataset_dir, "data.geojson")
    (dataset_dir / "data.geojson").write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "id": "BD-1",
                        "properties": {"name_en": "Dhaka"},
                        "geometry": {"type": "Point", "coordinates": [90.4, 23.8]},
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    dataset = ingest_dataset(metadata)
    assert dataset.records[0]["id"] == "BD-1"
    assert dataset.records[0]["name_en"] == "Dhaka"
    assert dataset.records[0]["geometry"]["type"] == "Point"
