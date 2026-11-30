from bangladesh_data import BangladeshData


def test_country_defaults_to_bengali():
    country = BangladeshData().country()
    assert country.name == "বাংলাদেশ"
    assert country.code == "BD"


def test_country_supports_english():
    country = BangladeshData(language="en-BD").country()
    assert country.name == "Bangladesh"


def test_empty_dataset_registry_is_explicit():
    assert BangladeshData().datasets() == []
