import pytest
from bangladesh_data import BangladeshData, DatasetNotFoundError


def test_missing_dataset_has_explicit_error():
    with pytest.raises(DatasetNotFoundError):
        BangladeshData().get_dataset("bd.geography.divisions")
