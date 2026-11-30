import json

from bangladesh_catalog import build_catalog


def test_build_catalog_is_deterministic(tmp_path):
    source = tmp_path / "datasets"
    item = source / "geography" / "divisions"
    item.mkdir(parents=True)
    (item / "dataset.json").write_text(
        json.dumps({"id": "bd.geography.divisions"}), encoding="utf-8"
    )
    first = build_catalog(source, tmp_path / "out-a")
    second = build_catalog(source, tmp_path / "out-b")
    assert first == second
    assert first["count"] == 1
