from bangladesh_data.localization import normalize_text


def test_normalize_text_uses_nfc():
    assert normalize_text("বাংলাদেশ") == "বাংলাদেশ"
