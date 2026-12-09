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


def test_save_snippet_with_code(tmp_path):
    from nuvrak.core.loader import load_python_snippet
    from nuvrak.core.writer import save_snippet

    data = {
        "name": "Multi Column Join",
        "technology": "pyspark",
        "category": "joins",
        "tags": ["pyspark", "joins"],
        "description": "Join on multiple columns.",
        "status": "collected",
    }

    path = save_snippet(
        tmp_path,
        data,
        "python",
        code='df1.join(df2, on=["id", "date"], how="inner")',
    )

    text = path.read_text(encoding="utf-8")
    assert 'df1.join(df2, on=["id", "date"], how="inner")' in text
    metadata = load_python_snippet(path)
    assert metadata.name == "Multi Column Join"


def test_save_cheatsheet_writes_yaml_and_markdown(tmp_path):
    from nuvrak.core.loader import load_metadata
    from nuvrak.core.writer import save_cheatsheet

    data = {
        "name": "PySpark Joins Cheatsheet",
        "technology": "pyspark",
        "category": "joins",
        "tags": ["pyspark", "joins"],
        "description": "Quick reference for PySpark joins.",
        "status": "collected",
    }

    yaml_path = save_cheatsheet(tmp_path, data, content="# Joins\n\n```python\ndf1.join(df2)\n```")
    md_path = yaml_path.with_suffix(".md")

    assert yaml_path.exists()
    assert md_path.exists()

    metadata = load_metadata(yaml_path)
    assert metadata.name == "PySpark Joins Cheatsheet"
    assert metadata.type == "cheatsheet"
    assert metadata.path == md_path

    with pytest.raises(FileExistsError):
        save_cheatsheet(tmp_path, data)
