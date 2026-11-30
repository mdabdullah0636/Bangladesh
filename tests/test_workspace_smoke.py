from bangladesh_data import BangladeshData
from bangladesh_sdk import Bangladesh


def test_workspace_packages_import_together():
    assert BangladeshData().country().code == "BD"
    with Bangladesh(offline=True) as client:
        assert client.country.get().name == "বাংলাদেশ"
