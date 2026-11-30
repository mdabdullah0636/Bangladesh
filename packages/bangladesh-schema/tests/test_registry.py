from bangladesh_schema import SchemaRegistry, validate_document


def test_builtin_registry_loads_contract_schemas():
    registry = SchemaRegistry.builtin()
    expected = {
        "administrative-record",
        "dataset",
        "localized-name",
        "manifest",
        "provenance",
        "record",
    }
    assert expected <= set(registry.ids())


def test_builtin_localized_name_schema_accepts_bengali_and_english():
    registry = SchemaRegistry.builtin()
    schema = registry.get("localized-name")
    assert validate_document({"bn": "বাংলাদেশ"}, schema).valid
    assert validate_document({"en": "Bangladesh"}, schema).valid


def test_builtin_localized_name_schema_rejects_empty_names():
    registry = SchemaRegistry.builtin()
    schema = registry.get("localized-name")
    result = validate_document({"en": ""}, schema)
    assert not result.valid
