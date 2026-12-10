import os

from nuvrak.core.store import KnowledgeStore


def _populate_sample_repo(root):
    py_dir = root / "pyspark" / "snippets"
    py_dir.mkdir(parents=True)
    (py_dir / "broadcast-join.py").write_text(
        '''"""
Broadcast Join

Category: joins
Tags: broadcast, performance
Status: tested

Optimize joins by broadcasting a small DataFrame.
"""

from pyspark.sql.functions import broadcast

result = large_df.join(broadcast(small_df), on="id", how="inner")
''',
        encoding="utf-8",
    )
    (py_dir / "delta-merge.py").write_text(
        '''"""
Delta Lake Insert Only

Category: delta-lake
Tags: delta, merge
Status: collected

Backfill historical records into a Delta table.
"""

(
    deltaTable.alias("t")
    .merge(updates.alias("s"), "t.loan_id = s.loan_id")
    .whenNotMatchedInsertAll()
    .execute()
)
''',
        encoding="utf-8",
    )
    (py_dir / "rdd-broadcast.py").write_text(
        '''"""
RDD Broadcast Lookup

Category: joins
Tags: rdd, broadcast
Status: collected

Broadcast a Python dictionary for RDD lookups.
"""

lookup_bc = sc.broadcast(mapping_dict)
''',
        encoding="utf-8",
    )

    cs_dir = root / "python" / "cheatsheets"
    cs_dir.mkdir(parents=True)
    (cs_dir / "dicts.yaml").write_text(
        """name: Python Dicts
type: cheatsheet
technology: python
category: data-structures
tags:
  - dict
description: Quick dictionary reference.
status: collected
""",
        encoding="utf-8",
    )
    (cs_dir / "dicts.md").write_text(
        """# Python Dicts

Use the union operator:

```python
merged_dict = left_cfg | right_cfg
```
""",
        encoding="utf-8",
    )


def test_store_incremental_sync_tracks_add_edit_delete(tmp_path):
    knowledge_dir = tmp_path / "knowledge"
    db_path = tmp_path / "cache" / "index.db"
    _populate_sample_repo(knowledge_dir)

    with KnowledgeStore(knowledge_dir, db_path=db_path, auto_sync=False) as store:
        first = store.sync()
        assert first.added == 4
        assert first.updated == 0
        assert first.removed == 0
        assert first.total == 4

        # Second sync with no file changes should touch nothing.
        warm = store.sync()
        assert warm.added == 0
        assert warm.updated == 0
        assert warm.removed == 0
        assert warm.unchanged == 4

        # Edit a markdown cheatsheet content file.
        md_file = knowledge_dir / "python" / "cheatsheets" / "dicts.md"
        md_file.write_text("# Python Dicts\n\n`setdefault_example = d.setdefault('k', 0)`\n", encoding="utf-8")
        st = md_file.stat()
        os.utime(md_file, ns=(st.st_atime_ns, st.st_mtime_ns + 2_000_000))

        after_edit = store.sync()
        assert after_edit.updated == 1
        assert after_edit.unchanged == 3

        hits = store.search("setdefault_example")
        assert len(hits) == 1
        assert hits[0].metadata.name == "Python Dicts"
        assert "code" in hits[0].matched_in
        assert hits[0].match_snippet is not None
        assert "setdefault_example" in hits[0].match_snippet

        # Delete a snippet file.
        (knowledge_dir / "pyspark" / "snippets" / "rdd-broadcast.py").unlink()
        after_delete = store.sync()
        assert after_delete.removed == 1
        assert after_delete.total == 3


def test_store_searches_code_body_camelcase_phrases_operators_and_fuzzy(tmp_path):
    knowledge_dir = tmp_path / "knowledge"
    db_path = tmp_path / "cache" / "index.db"
    _populate_sample_repo(knowledge_dir)

    with KnowledgeStore(knowledge_dir, db_path=db_path) as store:
        # Match symbol present ONLY inside code body
        code_hits = store.search("whenNotMatchedInsertAll")
        assert len(code_hits) == 1
        assert code_hits[0].metadata.name == "Delta Lake Insert Only"
        assert "code" in code_hits[0].matched_in
        assert code_hits[0].match_line == 4
        assert "whenNotMatchedInsertAll" in (code_hits[0].match_snippet or "")

        # Match split camelCase tokens from code body
        camel_hits = store.search("not matched insert all")
        assert len(camel_hits) == 1
        assert camel_hits[0].metadata.name == "Delta Lake Insert Only"

        # Exact phrase inside snake_case code identifier
        phrase_hits = store.search('"loan id"')
        assert len(phrase_hits) == 1
        assert phrase_hits[0].metadata.name == "Delta Lake Insert Only"

        # Operator + exclusion
        filtered_hits = store.search("tech:pyspark broadcast -rdd")
        assert [h.metadata.name for h in filtered_hits] == ["Broadcast Join"]

        # Language operator
        md_hits = store.search("lang:md union")
        assert [h.metadata.name for h in md_hits] == ["Python Dicts"]

        # Fuzzy typo tolerance
        fuzzy_hits = store.search("brodcast")
        assert len(fuzzy_hits) >= 1
        assert all(h.fuzzy for h in fuzzy_hits)
        assert fuzzy_hits[0].metadata.name == "Broadcast Join"


def test_store_recovers_from_corrupted_db_file(tmp_path):
    knowledge_dir = tmp_path / "knowledge"
    db_path = tmp_path / "cache" / "index.db"
    _populate_sample_repo(knowledge_dir)

    db_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.write_bytes(b"not a valid sqlite database")

    with KnowledgeStore(knowledge_dir, db_path=db_path) as store:
        hits = store.search("Broadcast Join")
        assert hits
        assert hits[0].metadata.name == "Broadcast Join"
