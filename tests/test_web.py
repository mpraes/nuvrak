import gzip
import json
import threading
import urllib.error
import urllib.request

import pytest
from typer.testing import CliRunner

from nuvrak import cli
from nuvrak.web.highlighting import (
    get_pygments_css,
    highlight_code,
    render_markdown,
    strip_snippet_header,
)
from nuvrak.web.index import KnowledgeIndex
from nuvrak.web.server import create_server

runner = CliRunner()


def build_sample_knowledge(root):
    """Populate a temporary knowledge directory with snippet, reference, and cheatsheet."""
    py_dir = root / "pyspark" / "snippets"
    py_dir.mkdir(parents=True)
    (py_dir / "broadcast-join.py").write_text(
        '''"""
Broadcast Join

Category: joins
Tags: broadcast, performance, optimization
Status: tested

Optimize joins by broadcasting the smaller DataFrame.
"""

from pyspark.sql.functions import broadcast

result = large_df.join(broadcast(small_df), on="id", how="inner")
''',
        encoding="utf-8",
    )

    (py_dir / "header-only.py").write_text(
        '''"""
Header Only Snippet

Category: dataframe
Tags: stub
Status: collected

Waiting for code body.
"""
''',
        encoding="utf-8",
    )

    sql_dir = root / "sql" / "snippets"
    sql_dir.mkdir(parents=True)
    (sql_dir / "running-total.sql").write_text(
        """/*
Running Total

Category: window-functions
Tags: sum, cumulative
Status: collected

Calculate cumulative sales values.
*/

SELECT
    dt,
    SUM(amount) OVER (ORDER BY dt) AS running_total
FROM sales;
""",
        encoding="utf-8",
    )

    ref_dir = root / "databricks" / "references"
    ref_dir.mkdir(parents=True)
    (ref_dir / "delta-merge.yaml").write_text(
        """name: Delta Lake Merge
type: reference
technology: databricks
category: delta-lake
url: https://docs.delta.io/latest/delta-update.html
tags:
  - delta
  - merge
description: Delta Lake upsert documentation.
status: reviewed
""",
        encoding="utf-8",
    )

    cs_dir = root / "python" / "cheatsheets"
    cs_dir.mkdir(parents=True)
    (cs_dir / "dicts.yaml").write_text(
        """name: Python Dicts Cheatsheet
type: cheatsheet
technology: python
category: data-structures
tags:
  - dict
  - mapping
description: Quick dictionary patterns.
status: collected
""",
        encoding="utf-8",
    )
    (cs_dir / "dicts.md").write_text(
        """# Python Dicts

```python
merged = a | b
```
""",
        encoding="utf-8",
    )


def test_strip_snippet_header_python_and_sql():
    py_src = '"""\nTitle\n\nCategory: joins\n"""\n\nimport os\nprint(os.name)\n'
    assert strip_snippet_header(py_src, ".py") == "import os\nprint(os.name)\n"

    sql_src = "/*\nTitle\n\nCategory: cte\n*/\n\nSELECT 1;\n"
    assert strip_snippet_header(sql_src, ".sql") == "SELECT 1;\n"

    stub_py = '"""\nStub\n\nCategory: joins\n"""\n'
    assert strip_snippet_header(stub_py, ".py") == ""


def test_highlight_code_renders_formatted_pre_code_with_lines():
    rendered = highlight_code("def add(a, b):\n    return a + b\n", "python")
    assert "<pre>" in rendered
    assert "<code>" in rendered
    assert '<span class="code-line">' in rendered
    assert "codehilite" in rendered
    assert "def" in rendered


def test_render_markdown_includes_highlighted_code_and_copy_button():
    html_output = render_markdown("# Heading\n\n```sql\nSELECT 1;\n```\n")
    assert "<h1>Heading</h1>" in html_output
    assert "md-copy-btn" in html_output
    assert 'data-copy-text="SELECT 1;\n"' in html_output
    assert "<pre>" in html_output
    assert "<code>" in html_output


def test_get_pygments_css_returns_token_rules():
    css = get_pygments_css()
    assert ".codehilite" in css


def test_knowledge_index_search_facets_and_detail(tmp_path):
    build_sample_knowledge(tmp_path)
    index = KnowledgeIndex(tmp_path)

    assert index.count == 5
    catalog = index.list_all()
    assert catalog["total"] == 5
    assert {t["value"] for t in catalog["facets"]["technologies"]} == {
        "pyspark",
        "sql",
        "databricks",
        "python",
    }

    search_res = index.search("broadcast", technology="pyspark", resource_type="snippet")
    assert search_res["total"] == 1
    hit = search_res["items"][0]
    assert hit["name"] == "Broadcast Join"

    detail = index.get_detail(hit["id"])
    assert detail is not None
    assert detail["language"] == "python"
    assert detail["has_stripped_header"] is True
    assert "from pyspark.sql.functions import broadcast" in detail["code"]
    assert "Category: joins" not in detail["code"]
    assert "Category: joins" in detail["raw_content"]
    assert "<pre>" in detail["code_html"]
    assert "<code>" in detail["code_html"]

    # Header-only snippet returns empty code but preserves raw_content
    stub = index.search("Header Only")["items"][0]
    stub_detail = index.get_detail(stub["id"])
    assert stub_detail["code"] == ""
    assert "Header Only Snippet" in stub_detail["raw_content"]

    # Cheatsheet renders markdown HTML
    cs = index.search("Dicts")["items"][0]
    cs_detail = index.get_detail(cs["id"])
    assert cs_detail["markdown_html"] is not None
    assert "md-copy-btn" in cs_detail["markdown_html"]


def test_knowledge_index_invalidates_cache_on_file_edit(tmp_path):
    build_sample_knowledge(tmp_path)
    index = KnowledgeIndex(tmp_path)

    hit = index.search("Running Total")["items"][0]
    before = index.get_detail(hit["id"])
    assert "FROM sales;" in before["code"]

    sql_file = tmp_path / "sql" / "snippets" / "running-total.sql"
    updated = sql_file.read_text(encoding="utf-8").replace("FROM sales;", "FROM orders;")
    sql_file.write_text(updated, encoding="utf-8")

    # Force a distinct mtime in case filesystem resolution is coarse
    stat = sql_file.stat()
    import os

    os.utime(sql_file, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000))

    after = index.get_detail(hit["id"])
    assert "FROM orders;" in after["code"]


@pytest.fixture
def live_server(tmp_path):
    build_sample_knowledge(tmp_path)
    server = create_server(tmp_path, host="127.0.0.1", port=0, quiet=True)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}", tmp_path
    finally:
        server.shutdown()
        server.server_close()


def _http_get(url: str, *, accept_gzip: bool = False):
    headers = {"Accept-Encoding": "gzip"} if accept_gzip else {}
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=5) as resp:
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        return resp.status, dict(resp.headers), raw


def test_http_server_serves_ui_and_api(live_server):
    base_url, tmp_path = live_server

    status, headers, body = _http_get(f"{base_url}/")
    assert status == 200
    assert "text/html" in headers["Content-Type"]
    assert b"Nuvrak" in body

    status, headers, css_body = _http_get(f"{base_url}/static/styles.css", accept_gzip=True)
    assert status == 200
    assert "text/css" in headers["Content-Type"]
    assert b".codehilite" in css_body

    status, headers, js_body = _http_get(f"{base_url}/static/app.js")
    assert status == 200
    assert "javascript" in headers["Content-Type"]
    assert b"copyTextToClipboard" in js_body

    status, _, health_raw = _http_get(f"{base_url}/api/health")
    assert status == 200
    assert json.loads(health_raw) == {"status": "ok", "count": 5}

    status, _, resources_raw = _http_get(f"{base_url}/api/resources", accept_gzip=True)
    assert status == 200
    resources = json.loads(resources_raw)
    assert resources["total"] == 5

    status, _, search_raw = _http_get(f"{base_url}/api/search?q=running+total&technology=sql")
    assert status == 200
    search_data = json.loads(search_raw)
    assert search_data["total"] == 1
    resource_id = search_data["items"][0]["id"]

    status, _, detail_raw = _http_get(f"{base_url}/api/resources/{resource_id}")
    assert status == 200
    detail = json.loads(detail_raw)
    assert detail["name"] == "Running Total"
    assert "SELECT" in detail["code"]
    assert "<pre>" in detail["code_html"]
    assert "<code>" in detail["code_html"]

    # Missing resource returns 404 JSON
    with pytest.raises(urllib.error.HTTPError) as exc_info:
        _http_get(f"{base_url}/api/resources/does-not-exist")
    assert exc_info.value.code == 404

    # POST /api/reload picks up newly added resources
    new_ref = tmp_path / "databricks" / "references" / "unity-catalog.yaml"
    new_ref.write_text(
        """name: Unity Catalog
type: reference
technology: databricks
category: unity-catalog
url: https://docs.databricks.com/en/data-governance/unity-catalog/index.html
tags:
  - governance
status: collected
""",
        encoding="utf-8",
    )
    req = urllib.request.Request(f"{base_url}/api/reload", method="POST")
    with urllib.request.urlopen(req, timeout=5) as resp:
        reloaded = json.loads(resp.read())
    assert reloaded["total"] == 6

    # Code-body search returns code match snippet and line number
    status, _, code_search_raw = _http_get(f"{base_url}/api/search?q=large_df")
    assert status == 200
    code_search = json.loads(code_search_raw)
    assert code_search["total"] == 1
    assert code_search["items"][0]["name"] == "Broadcast Join"
    assert "code" in code_search["items"][0]["matched_in"]
    assert "large_df" in code_search["items"][0]["match_snippet"]
    assert code_search["items"][0]["match_line"] == 3

    # Fuzzy search works over HTTP API
    status, _, fuzzy_raw = _http_get(f"{base_url}/api/search?q=brodcast")
    assert status == 200
    fuzzy_data = json.loads(fuzzy_raw)
    assert fuzzy_data["fuzzy"] is True
    assert fuzzy_data["items"][0]["name"] == "Broadcast Join"

    # Reactive facets reflect current query results
    assert fuzzy_data["facets"]["technologies"] == [{"value": "pyspark", "count": 1}]
    assert fuzzy_data["facets"]["types"] == [{"value": "snippet", "count": 1}]

    # Detail response includes related resources list
    detail_with_related = json.loads(
        _http_get(f"{base_url}/api/resources/{fuzzy_data['items'][0]['id']}")[2]
    )
    assert isinstance(detail_with_related["related"], list)


def test_related_resources_surfaces_shared_tags_and_complementary_types(tmp_path):
    build_sample_knowledge(tmp_path)
    # Add a reference sharing category + tag with Broadcast Join
    ref_dir = tmp_path / "pyspark" / "references"
    ref_dir.mkdir(parents=True)
    (ref_dir / "broadcast-docs.yaml").write_text(
        """name: Spark Broadcast Join Docs
type: reference
technology: pyspark
category: joins
url: https://spark.apache.org/docs/latest/sql-performance-tuning.html
tags:
  - broadcast
  - performance
status: collected
""",
        encoding="utf-8",
    )

    index = KnowledgeIndex(tmp_path)
    try:
        hit = index.search("Broadcast Join")["items"][0]
        detail = index.get_detail(hit["id"])
        assert detail is not None
        assert detail["related"]
        assert detail["related"][0]["name"] == "Spark Broadcast Join Docs"
        assert detail["related"][0]["type"] == "reference"
    finally:
        index.close()


def test_cli_serve_invokes_web_server(monkeypatch, tmp_path):
    captured = {}

    def fake_serve(knowledge_dir, host="127.0.0.1", port=8000, open_browser=False):
        captured["knowledge_dir"] = knowledge_dir
        captured["host"] = host
        captured["port"] = port
        captured["open_browser"] = open_browser

    monkeypatch.setattr(cli, "KNOWLEDGE_DIR", tmp_path)
    monkeypatch.setattr("nuvrak.web.server.serve", fake_serve)

    result = runner.invoke(
        cli.app,
        ["serve", "--host", "0.0.0.0", "--port", "9090", "--open"],
    )

    assert result.exit_code == 0
    assert captured == {
        "knowledge_dir": tmp_path,
        "host": "0.0.0.0",
        "port": 9090,
        "open_browser": True,
    }
