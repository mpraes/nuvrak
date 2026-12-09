from pathlib import Path

from nuvrak.core.loader import load_all_metadata
from nuvrak.core.search import search_metadata


def test_search_by_tag():
    metadata = load_all_metadata(Path("knowledge"))

    results = search_metadata(metadata, "performance")

    assert len(results) >= 1
    assert any(item.name == "Broadcast Join" for item in results)


def test_search_empty_query():
    metadata = load_all_metadata(Path("knowledge"))

    results = search_metadata(metadata, "")

    assert results == []


def test_search_without_results():
    metadata = load_all_metadata(Path("knowledge"))

    results = search_metadata(metadata, "nonexistent-content")

    assert results == []


def test_search_multiple_terms():
    metadata = load_all_metadata(Path("knowledge"))

    results = search_metadata(metadata, "broadcast join")

    assert results
    assert results[0].name == "Broadcast Join"


def test_search_is_case_insensitive():
    metadata = load_all_metadata(Path("knowledge"))

    results = search_metadata(metadata, "BROADCAST JOIN")

    assert results
    assert results[0].name == "Broadcast Join"


def test_search_requires_all_terms():
    metadata = load_all_metadata(Path("knowledge"))

    results = search_metadata(metadata, "broadcast nonexistent")

    assert results == []


def test_search_ranks_exact_name_first():
    metadata = load_all_metadata(Path("knowledge"))

    results = search_metadata(metadata, "monthly revenue")

    assert results
    assert results[0].name == "Monthly Revenue"
