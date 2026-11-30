from bangladesh_schema import validate_document


def test_validate_document_accepts_valid_document():
    result = validate_document(
        {"name": "বাংলাদেশ"}, {"type": "object", "required": ["name"]}
    )
    assert result.valid
    assert result.errors == ()


def test_validate_document_reports_invalid_document():
    result = validate_document({}, {"type": "object", "required": ["name"]})
    assert not result.valid
    assert "name" in result.errors[0]
