import pytest

from nuvrak.core.loader import parse_python_docstring
from nuvrak.core.metadata import validate_metadata


def test_parse_python_docstring():
    docstring = """
    Broadcast Join

    Category: joins
    Tags: performance, optimization
    Status: tested

    Optimize joins using broadcast.
    """

    metadata = parse_python_docstring(docstring, "pyspark")

    assert metadata["name"] == "Broadcast Join"
    assert metadata["type"] == "snippet"
    assert metadata["technology"] == "pyspark"
    assert metadata["category"] == "joins"
    assert metadata["tags"] == ["performance", "optimization"]
    assert metadata["status"] == "tested"
    assert metadata["description"] == "Optimize joins using broadcast."


def test_parse_docstring_without_optional_fields():
    docstring = """
    Simple Example

    Category: basics

    A simple example.
    """

    metadata = parse_python_docstring(docstring, "python")

    assert metadata["tags"] == []
    assert metadata["status"] == "collected"
    assert metadata["description"] == "A simple example."


def test_missing_category_is_invalid():
    docstring = """
    Invalid Snippet

    A snippet without category.
    """

    metadata = parse_python_docstring(docstring, "python")

    with pytest.raises(ValueError, match="Missing required fields"):
        validate_metadata(metadata)


def test_invalid_status_is_rejected():
    docstring = """
    Invalid Snippet

    Category: basics
    Status: unknown
    """

    metadata = parse_python_docstring(docstring, "python")

    with pytest.raises(ValueError, match="Invalid status"):
        validate_metadata(metadata)


def test_parse_sql_comment():
    from nuvrak.core.loader import parse_sql_comment

    comment = """
    Deduplicate Records

    Category: data-cleaning
    Tags: sql, deduplication
    Status: tested

    Remove duplicate records using ROW_NUMBER.
    """

    metadata = parse_sql_comment(comment, "sql")

    assert metadata["name"] == "Deduplicate Records"
    assert metadata["technology"] == "sql"
    assert metadata["category"] == "data-cleaning"
    assert metadata["tags"] == ["sql", "deduplication"]
    assert metadata["status"] == "tested"
    assert metadata["description"] == ("Remove duplicate records using ROW_NUMBER.")


def test_load_sql_snippet(tmp_path):
    from nuvrak.core.loader import load_sql_snippet

    snippet_dir = tmp_path / "sql" / "snippets"
    snippet_dir.mkdir(parents=True)
    snippet = snippet_dir / "deduplicate.sql"
    snippet.write_text(
        """/*
Deduplicate Records
Category: data-cleaning
Tags: sql, deduplication
Status: tested

Remove duplicate records.
*/

SELECT * FROM customers;
""",
        encoding="utf-8",
    )

    metadata = load_sql_snippet(snippet)

    assert metadata.name == "Deduplicate Records"
    assert metadata.type == "snippet"
    assert metadata.technology == "sql"
    assert metadata.path == snippet


def test_load_sql_snippet_without_comment_fails(tmp_path):
    from nuvrak.core.loader import load_sql_snippet

    snippet = tmp_path / "invalid.sql"
    snippet.write_text("SELECT 1;", encoding="utf-8")

    with pytest.raises(ValueError, match="metadata block comment"):
        load_sql_snippet(snippet)
