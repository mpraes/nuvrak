
from io import StringIO

from rich.console import Console
from typer.testing import CliRunner

from nuvrak import cli

runner = CliRunner()


def create_reference(root):
    """Create a reference resource in a temporary knowledge directory."""
    resource_dir = root / "pyspark" / "references"
    resource_dir.mkdir(parents=True)

    resource_file = resource_dir / "functions.yaml"
    resource_file.write_text(
        """
name: PySpark SQL Functions
type: reference
technology: pyspark
category: functions
tags:
  - pyspark
  - sql
  - functions
description: PySpark SQL functions reference.
url: https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/functions.html
status: collected
""".strip(),
        encoding="utf-8",
    )


def create_sql_snippet(root):
    """Create a SQL snippet in a temporary knowledge directory."""
    snippet_dir = root / "sql" / "snippets"
    snippet_dir.mkdir(parents=True)

    snippet_file = snippet_dir / "rank.sql"
    snippet_file.write_text(
        """
/*
Rank

Category: window-functions
Tags: ranking, dense-rank
Status: collected

Calculate ranking values using SQL window functions.
*/

SELECT
    employee_id,
    DENSE_RANK() OVER (
        ORDER BY salary DESC
    ) AS salary_rank
FROM employees;
""".strip(),
        encoding="utf-8",
    )


def patch_console(monkeypatch):
    """Capture Rich console output."""
    buffer = StringIO()
    monkeypatch.setattr(
        cli,
        "console",
        Console(file=buffer, force_terminal=False, width=120, no_color=True),
    )
    return buffer


def test_show_prints_resource_details(tmp_path, monkeypatch):
    create_reference(tmp_path)
    monkeypatch.setattr(cli, "KNOWLEDGE_DIR", tmp_path)
    buffer = patch_console(monkeypatch)

    result = runner.invoke(cli.app, ["show", "PySpark SQL Functions"])

    assert result.exit_code == 0
    output = buffer.getvalue()
    assert "PySpark SQL Functions" in output
    assert "pyspark" in output
    assert "reference" in output
    assert "functions" in output
    assert "collected" in output
    assert "pyspark, sql, functions" in output
    assert (
        "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/functions.html"
        in output
    )


def test_read_prints_resource_content(tmp_path, monkeypatch):
    create_sql_snippet(tmp_path)
    monkeypatch.setattr(cli, "KNOWLEDGE_DIR", tmp_path)
    buffer = patch_console(monkeypatch)

    result = runner.invoke(cli.app, ["read", "Rank"])

    assert result.exit_code == 0
    output = buffer.getvalue()
    assert "DENSE_RANK()" in output
    assert "ORDER BY salary DESC" in output
    assert "FROM employees" in output


def test_read_returns_error_for_unknown_resource(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "KNOWLEDGE_DIR", tmp_path)

    result = runner.invoke(cli.app, ["read", "Unknown Resource"])

    assert result.exit_code == 1
    assert "Resource not found" in result.output


def test_read_returns_error_when_content_is_unavailable(tmp_path, monkeypatch):
    create_reference(tmp_path)
    monkeypatch.setattr(cli, "KNOWLEDGE_DIR", tmp_path)

    result = runner.invoke(cli.app, ["read", "PySpark SQL Functions"])

    assert result.exit_code == 1
    assert "No content available" in result.output


def test_add_snippet_command_creates_snippet(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "KNOWLEDGE_DIR", tmp_path)
    buffer = patch_console(monkeypatch)

    result = runner.invoke(
        cli.app,
        [
            "add-snippet",
            "--name",
            "PySpark Multi Column Join",
            "--technology",
            "pyspark",
            "--category",
            "joins",
            "--language",
            "python",
            "--tags",
            "pyspark,joins,multi-column",
            "--description",
            "Join two DataFrames on multiple columns.",
            "--code",
            'df1.join(df2, on=["id", "date"], how="inner")',
        ],
    )

    assert result.exit_code == 0
    assert "Snippet saved:" in buffer.getvalue()

    snippet_path = tmp_path / "pyspark" / "snippets" / "pyspark-multi-column-join.py"
    assert snippet_path.exists()
    content = snippet_path.read_text(encoding="utf-8")
    assert "PySpark Multi Column Join" in content
    assert 'df1.join(df2, on=["id", "date"], how="inner")' in content


def test_add_snippet_unescapes_inline_newlines(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "KNOWLEDGE_DIR", tmp_path)
    patch_console(monkeypatch)

    result = runner.invoke(
        cli.app,
        [
            "add-snippet",
            "--name",
            "MLlib Pipeline",
            "--technology",
            "pyspark",
            "--category",
            "transformations",
            "--language",
            "python",
            "--code",
            "StringIndexer()\\nVectorAssembler()\\nPipeline()",
        ],
    )

    assert result.exit_code == 0
    snippet_path = tmp_path / "pyspark" / "snippets" / "mllib-pipeline.py"
    content = snippet_path.read_text(encoding="utf-8")
    assert "\\n" not in content
    assert "StringIndexer()\nVectorAssembler()\nPipeline()\n" in content


def test_add_cheatsheet_command_creates_yaml_and_md(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "KNOWLEDGE_DIR", tmp_path)
    buffer = patch_console(monkeypatch)

    result = runner.invoke(
        cli.app,
        [
            "add-cheatsheet",
            "--name",
            "PySpark Joins",
            "--technology",
            "pyspark",
            "--category",
            "joins",
            "--tags",
            "pyspark,joins",
            "--content",
            "# PySpark Joins\n\n`df1.join(df2, on=['id'])`",
        ],
    )

    assert result.exit_code == 0
    assert "Cheatsheet saved:" in buffer.getvalue()

    yaml_path = tmp_path / "pyspark" / "cheatsheets" / "pyspark-joins.yaml"
    md_path = tmp_path / "pyspark" / "cheatsheets" / "pyspark-joins.md"
    assert yaml_path.exists()
    assert md_path.exists()
    assert "# PySpark Joins" in md_path.read_text(encoding="utf-8")


def test_search_and_reindex_cli_commands(tmp_path, monkeypatch):
    create_sql_snippet(tmp_path)
    create_reference(tmp_path)
    monkeypatch.setattr(cli, "KNOWLEDGE_DIR", tmp_path)
    buffer = patch_console(monkeypatch)

    reindex_res = runner.invoke(cli.app, ["reindex"])
    assert reindex_res.exit_code == 0
    assert "Reindexed 2 resources" in buffer.getvalue()

    buffer.truncate(0)
    buffer.seek(0)
    search_res = runner.invoke(cli.app, ["search", "DENSE_RANK"])
    assert search_res.exit_code == 0
    output = buffer.getvalue()
    assert "Rank" in output
    assert "DENSE_RANK" in output
