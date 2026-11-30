from bangladesh_search import SearchIndex, build_index, search_records, transliterate


def test_search_finds_bengali_name():
    records = [{"id": "BD-1", "name_bn": "ঢাকা"}]
    assert search_records(records, "ঢাকা") == records


def test_english_query_matches_bengali_name_via_transliteration():
    records = [{"id": "BD-1", "name_bn": "ঢাকা", "name_en": "Dhaka"}]
    matches = search_records(records, "dhaka", fields=("name_bn", "name_en"))
    assert matches == records


def test_bengali_query_matches_english_name():
    records = [{"id": "BD-1", "name_bn": "ঢাকা", "name_en": "Dhaka"}]
    matches = search_records(records, "ঢাকা", fields=("name_bn", "name_en"))
    assert matches == records


def test_exact_name_match_ranks_before_partial_match():
    records = [
        {"id": "partial", "name_en": "Dhaka North"},
        {"id": "exact", "name_en": "Dhaka"},
    ]
    matches = search_records(records, "Dhaka", fields=("name_en",))
    assert [record["id"] for record in matches] == ["exact", "partial"]


def test_search_index_limit_and_length():
    index = build_index([{"id": str(i), "name_en": f"Dhaka {i}"} for i in range(5)])
    assert len(index) == 5
    assert len(index.search("Dhaka", limit=2)) == 2
    assert isinstance(index, SearchIndex)


def test_transliterate_returns_empty_for_non_bengali():
    assert transliterate("Dhaka") == ""
