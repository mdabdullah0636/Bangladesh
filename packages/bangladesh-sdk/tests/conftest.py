import json
from pathlib import Path

import pytest


def make_data_dir(root: Path) -> Path:
    geography = root / "geography"
    geography.mkdir(parents=True)
    (root / "manifest.json").write_text(
        json.dumps(
            {
                "manifest_version": "2.0.0",
                "datasets": [
                    {
                        "id": "bd.geography.divisions",
                        "path": "geography/divisions.json",
                        "version": "0.1.0",
                        "status": "unverified",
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
                    "parent_id": "BD",
                    "name": {"bn": "ঢাকা", "en": "Dhaka"},
                }
            ]
        ),
        encoding="utf-8",
    )
    return root


@pytest.fixture
def sdk_data_dir(tmp_path: Path) -> Path:
    return make_data_dir(tmp_path / "data")
