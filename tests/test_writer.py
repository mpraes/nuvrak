import pytest

from nuvrak.core.writer import generate_slug, save_metadata


def test_generate_slug():
    assert generate_slug("PySpark SQL Functions") == "pyspark-sql-functions"
    assert generate_slug("Window Functions & Ranking") == "window-functions-ranking"


def test_save_metadata(tmp_path):
    data = {
        "name": "Example Reference",
        "type": "reference",
        "technology": "pyspark",
        "category": "functions",
        "url": "https://example.com",
        "tags": ["spark"],
    }

    path = save_metadata(tmp_path, data)

    assert path.exists()
    assert path.name == "example-reference.yaml"


def test_save_snippet_writes_loadable_metadata(tmp_path):
    from nuvrak.core.loader import load_python_snippet, load_sql_snippet
    from nuvrak.core.writer import save_snippet

    data = {
        "name": "Broadcast Window",
        "technology": "pyspark",
        "category": "window-functions",
        "tags": ["pyspark", "performance"],
        "description": "Apply window functions over partitions.",
        "status": "collected",
    }

    sql_path = save_snippet(tmp_path, data, "sql")
    sql_text = sql_path.read_text(encoding="utf-8")

    assert "\\n" not in sql_text
    sql_metadata = load_sql_snippet(sql_path)
    assert sql_metadata.category == "window-functions"
    assert sql_metadata.technology == "pyspark"

    python_path = save_snippet(tmp_path, data, "python")
    python_text = python_path.read_text(encoding="utf-8")

    assert "\\n" not in python_text
    python_metadata = load_python_snippet(python_path)
    assert python_metadata.name == "Broadcast Window"
    assert python_metadata.category == "window-functions"


def test_prevent_duplicate_file(tmp_path):
    data = {
        "name": "Example Reference",
        "type": "reference",
        "technology": "pyspark",
        "category": "functions",
        "url": "https://example.com",
    }

    save_metadata(tmp_path, data)

    with pytest.raises(FileExistsError):
        save_metadata(tmp_path, data)
