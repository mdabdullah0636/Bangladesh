from pathlib import Path

from bangladesh_sdk import Bangladesh


def test_offline_country_resource():
    with Bangladesh(offline=True, language="bn-BD") as client:
        assert client.country.get().name == "বাংলাদেশ"


def test_offline_geography_is_empty_until_data_is_added():
    client = Bangladesh(offline=True)
    assert client.geo.divisions() == []
    client.close()


def test_offline_geography_uses_external_data_dir(sdk_data_dir: Path):
    with Bangladesh(offline=True, data_dir=sdk_data_dir) as client:
        divisions = client.geo.divisions()
        assert divisions[0]["id"] == "BD-ADM-DIV-DHA"
        assert client.data.records("bd.geography.divisions") == divisions
        assert client.search.search("Dhaka") == divisions
