from pathlib import Path

from nuvrak.core.loader import load_all_metadata
from nuvrak.core.metadata import Metadata
from nuvrak.core.search import (
    damerau_levenshtein,
    extract_match_snippet,
    parse_query,
    search_metadata,
)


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


def test_parse_query_operators_phrases_and_negations():
    parsed = parse_query('tech:pyspark tag:kafka "window function" -rdd -type:reference')

    assert parsed.filters == {"technology": ["pyspark"], "tag": ["kafka"]}
    assert parsed.excluded_filters == {"type": ["reference"]}
    assert parsed.phrases == ["window function"]
    assert parsed.excluded_terms == ["rdd"]
    assert parsed.terms == []


def test_search_accent_and_camelcase_normalization():
    items = [
        Metadata(
            name="Rename Column withColumnRenamed",
            type="snippet",
            technology="pyspark",
            category="transformations",
            tags=["withColumnRenamed"],
            description="Agregação e renomeação de colunas.",
        ),
        Metadata(
            name="Unrelated Item",
            type="snippet",
            technology="sql",
            category="basics",
            tags=["select"],
            description="Basic query.",
        ),
    ]

    assert [i.name for i in search_metadata(items, "agregacao")] == [
        "Rename Column withColumnRenamed"
    ]
    assert [i.name for i in search_metadata(items, "with column renamed")] == [
        "Rename Column withColumnRenamed"
    ]


def test_search_operators_negation_and_fuzzy_typos():
    items = [
        Metadata(
            name="Broadcast Join",
            type="snippet",
            technology="pyspark",
            category="joins",
            tags=["broadcast", "performance"],
            description="Broadcast a small DataFrame.",
        ),
        Metadata(
            name="RDD Broadcast Lookup",
            type="snippet",
            technology="pyspark",
            category="joins",
            tags=["rdd", "broadcast"],
            description="Map-side join using RDD broadcast.",
        ),
        Metadata(
            name="Delta Lake Merge",
            type="reference",
            technology="databricks",
            category="delta-lake",
            tags=["delta", "merge"],
            url="https://docs.delta.io/",
            description="Merge upsert documentation.",
        ),
    ]

    # Operator + negation
    res = search_metadata(items, "tech:pyspark broadcast -rdd")
    assert [i.name for i in res] == ["Broadcast Join"]

    # Filter-only operator
    res_db = search_metadata(items, "tech:databricks type:reference")
    assert [i.name for i in res_db] == ["Delta Lake Merge"]

    # Typo tolerance (transposition / missing letter)
    res_fuzzy = search_metadata(items, "brodcast")
    assert len(res_fuzzy) >= 1
    assert res_fuzzy[0].name == "Broadcast Join"


def test_damerau_levenshtein_and_snippet_extraction():
    assert damerau_levenshtein("broadcast", "brodcast") == 1
    assert damerau_levenshtein("join", "jion") == 1
    assert damerau_levenshtein("spark", "completelydifferent", max_dist=2) == 3

    code = "from pyspark.sql import functions as F\n\nres = df.withColumnRenamed('a', 'b')\n"
    line_no, snippet = extract_match_snippet(code, ["withcolumnrenamed"])
    assert line_no == 3
    assert snippet is not None
    assert "withColumnRenamed" in snippet
