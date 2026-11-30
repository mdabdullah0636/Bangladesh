from pathlib import Path

import pytest


@pytest.fixture
def sample_name():
    return "বাংলাদেশ"


@pytest.fixture
def geography_data_dir() -> Path:
    return Path(__file__).parent / "fixtures" / "geography-data"
