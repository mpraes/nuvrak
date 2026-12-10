"""Incremental SQLite + FTS5 search index over Nuvrak's file-based knowledge base."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import sqlite3
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Self

from nuvrak.core.loader import (
    CONTENT_EXTENSIONS,
    load_metadata,
    load_sql_snippet,
    parse_python_docstring,
)
from nuvrak.core.metadata import Metadata, validate_metadata
from nuvrak.core.search import (
    ParsedQuery,
    SearchHit,
    expand_for_index,
    extract_match_snippet,
    find_fuzzy_matches,
    infer_language,
    matches_filters,
    max_fuzzy_distance,
    normalize_text,
    parse_query,
    tokenize_text,
)
from nuvrak.paths import INDEX_DB_PATH, KNOWLEDGE_DIR

SCHEMA_VERSION = 1

_SQL_HEADER_RE = re.compile(r"^\s*/\*.*?\*/\s*", re.DOTALL)

_SCHEMA_SQL = """
CREATE TABLE resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_key TEXT NOT NULL UNIQUE,
    content_path TEXT,
    source_mtime_ns INTEGER NOT NULL,
    content_mtime_ns INTEGER,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    technology TEXT NOT NULL,
    category TEXT NOT NULL,
    tags_json TEXT NOT NULL,
    description TEXT NOT NULL,
    url TEXT,
    status TEXT NOT NULL,
    language TEXT,
    content_text TEXT NOT NULL
);

CREATE INDEX idx_resources_tech ON resources(technology COLLATE NOCASE);
CREATE INDEX idx_resources_type ON resources(type COLLATE NOCASE);
CREATE INDEX idx_resources_category ON resources(category COLLATE NOCASE);
CREATE INDEX idx_resources_status ON resources(status COLLATE NOCASE);

CREATE VIRTUAL TABLE resources_fts USING fts5(
    name,
    tags,
    technology,
    category,
    description,
    content,
    tokenize='unicode61 remove_diacritics 2'
);
"""


@dataclass(slots=True)
class SyncStats:
    """Summary of an incremental filesystem-to-SQLite index sync."""

    added: int = 0
    updated: int = 0
    removed: int = 0
    unchanged: int = 0
    total: int = 0


def default_index_db_path(knowledge_dir: Path) -> Path:
    """Return the default SQLite cache path for a given knowledge directory."""

    resolved = knowledge_dir.resolve()
    if resolved == KNOWLEDGE_DIR.resolve():
        return INDEX_DB_PATH

    digest = hashlib.sha256(str(resolved).encode("utf-8")).hexdigest()[:16]
    return Path(tempfile.gettempdir()) / "nuvrak-index" / f"index-{digest}.db"


def _strip_python_header_from_ast(source: str, module: ast.Module) -> str:
    if (
        module.body
        and isinstance(module.body[0], ast.Expr)
        and isinstance(module.body[0].value, ast.Constant)
        and isinstance(module.body[0].value.value, str)
    ):
        end_line = module.body[0].end_lineno or 0
        lines = source.splitlines(keepends=True)
        return "".join(lines[end_line:]).lstrip("\r\n")
    return source


def _strip_sql_header(source: str) -> str:
    return _SQL_HEADER_RE.sub("", source, count=1).lstrip("\r\n")


def _load_resource_and_content(
    source_path: Path,
    content_path: Path | None,
) -> tuple[Metadata, str]:
    """Load Metadata and clean searchable body text for a single knowledge resource."""

    suffix = source_path.suffix.lower()

    if suffix == ".py":
        source = source_path.read_text(encoding="utf-8")
        module = ast.parse(source, filename=str(source_path))
        docstring = ast.get_docstring(module)
        if not docstring:
            raise ValueError(f"Snippet has no module docstring: {source_path}")
        technology = source_path.parent.parent.name
        data = parse_python_docstring(docstring, technology)
        validate_metadata(data)
        data["path"] = source_path
        meta = Metadata(**data)
        body = _strip_python_header_from_ast(source, module)
        return meta, body

    if suffix == ".sql":
        meta = load_sql_snippet(source_path)
        source = source_path.read_text(encoding="utf-8")
        body = _strip_sql_header(source)
        return meta, body

    meta = load_metadata(source_path)
    body = ""
    if content_path is not None and content_path.exists():
        body = content_path.read_text(encoding="utf-8")
    elif meta.path is not None and meta.path.exists():
        body = meta.path.read_text(encoding="utf-8")
    return meta, body


def _discover_sources(
    knowledge_dir: Path,
) -> dict[str, tuple[Path, Path | None, int, int | None]]:
    """Scan knowledge_dir via stat() only to detect additions, edits, and deletions."""

    discovered: dict[str, tuple[Path, Path | None, int, int | None]] = {}
    if not knowledge_dir.exists():
        return discovered

    for path in knowledge_dir.rglob("*.yaml"):
        if path.parent.name == "snippets":
            continue
        doc_key = path.relative_to(knowledge_dir).as_posix()
        source_mtime = path.stat().st_mtime_ns
        content_path: Path | None = None
        content_mtime: int | None = None
        for ext in CONTENT_EXTENSIONS.get("cheatsheet", []):
            candidate = path.with_suffix(ext)
            if candidate.exists():
                content_path = candidate
                content_mtime = candidate.stat().st_mtime_ns
                break
        discovered[doc_key] = (path, content_path, source_mtime, content_mtime)

    for pattern in ("*.py", "*.sql"):
        for path in knowledge_dir.rglob(pattern):
            if path.parent.name != "snippets":
                continue
            doc_key = path.relative_to(knowledge_dir).as_posix()
            source_mtime = path.stat().st_mtime_ns
            discovered[doc_key] = (path, path, source_mtime, source_mtime)

    return discovered


class KnowledgeStore:
    """Thread-safe SQLite + FTS5 index synchronized incrementally with knowledge files."""

    def __init__(
        self,
        knowledge_dir: Path,
        *,
        db_path: Path | str | None = None,
        auto_sync: bool = True,
    ) -> None:
        self.knowledge_dir = knowledge_dir
        self._lock = threading.RLock()
        self._is_memory = str(db_path) == ":memory:"
        if db_path is None:
            self.db_path: Path | str = default_index_db_path(knowledge_dir)
        elif isinstance(db_path, Path):
            self.db_path = db_path
        else:
            self.db_path = ":memory:" if db_path == ":memory:" else Path(db_path)

        self._vocab_cache: set[str] | None = None
        self._conn = self._open_or_recover_connection()

        if auto_sync:
            self.sync()

    def _open_connection(self) -> sqlite3.Connection:
        if not self._is_memory and isinstance(self.db_path, Path):
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            target = str(self.db_path)
        else:
            target = ":memory:"

        conn = sqlite3.connect(target, check_same_thread=False, timeout=5.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 5000")
        if not self._is_memory:
            conn.execute("PRAGMA journal_mode = WAL")
            conn.execute("PRAGMA synchronous = NORMAL")
        return conn

    def _unlink_db_files(self) -> None:
        if not self._is_memory and isinstance(self.db_path, Path):
            for suffix in ("", "-wal", "-shm"):
                candidate = Path(f"{self.db_path}{suffix}")
                if candidate.exists():
                    candidate.unlink()

    def _open_or_recover_connection(self) -> sqlite3.Connection:
        conn: sqlite3.Connection | None = None
        try:
            conn = self._open_connection()
            self._conn = conn
            self._ensure_schema()
            return conn
        except sqlite3.DatabaseError:
            if conn is not None:
                conn.close()
            self._unlink_db_files()
            conn = self._open_connection()
            self._conn = conn
            self._recreate_schema()
            return conn

    def _recreate_schema(self) -> None:
        self._conn.executescript(
            """
            DROP TABLE IF EXISTS resources_fts;
            DROP TABLE IF EXISTS resources;
            """
        )
        self._conn.executescript(_SCHEMA_SQL)
        self._conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
        self._conn.commit()
        self._vocab_cache = None

    def _ensure_schema(self) -> None:
        version = self._conn.execute("PRAGMA user_version").fetchone()[0]
        has_table = self._conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='resources'"
        ).fetchone()
        has_fts = self._conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='resources_fts'"
        ).fetchone()
        if version != SCHEMA_VERSION or not has_table or not has_fts:
            self._recreate_schema()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_args) -> None:
        self.close()

    def rebuild(self) -> SyncStats:
        """Drop and rebuild the entire SQLite FTS5 index from disk."""

        with self._lock:
            self._recreate_schema()
            return self.sync()

    def sync(self) -> SyncStats:
        """Incrementally synchronize the index with files in knowledge_dir."""

        with self._lock:
            discovered = _discover_sources(self.knowledge_dir)
            existing_rows = self._conn.execute(
                "SELECT id, doc_key, source_mtime_ns, content_mtime_ns FROM resources"
            ).fetchall()
            existing = {
                row["doc_key"]: (row["id"], row["source_mtime_ns"], row["content_mtime_ns"])
                for row in existing_rows
            }

            added = 0
            updated = 0
            removed = 0
            unchanged = 0
            mutated = False

            # Delete rows whose source files were removed.
            removed_keys = [key for key in existing if key not in discovered]
            for key in removed_keys:
                row_id = existing[key][0]
                self._conn.execute("DELETE FROM resources_fts WHERE rowid = ?", (row_id,))
                self._conn.execute("DELETE FROM resources WHERE id = ?", (row_id,))
                removed += 1
                mutated = True

            # Insert new files or re-parse modified files.
            for doc_key, (source_path, content_path, src_mtime, cnt_mtime) in sorted(
                discovered.items()
            ):
                prev = existing.get(doc_key)
                if prev is not None and prev[1] == src_mtime and prev[2] == cnt_mtime:
                    unchanged += 1
                    continue

                meta, body = _load_resource_and_content(source_path, content_path)
                rel_content = (
                    meta.path.relative_to(self.knowledge_dir).as_posix()
                    if meta.path is not None
                    else None
                )
                tags_json = json.dumps(meta.tags, ensure_ascii=False)
                language = infer_language(meta)

                if prev is None:
                    cursor = self._conn.execute(
                        """
                        INSERT INTO resources (
                            doc_key, content_path, source_mtime_ns, content_mtime_ns,
                            name, type, technology, category, tags_json,
                            description, url, status, language, content_text
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            doc_key,
                            rel_content,
                            src_mtime,
                            cnt_mtime,
                            meta.name,
                            meta.type,
                            meta.technology,
                            meta.category,
                            tags_json,
                            meta.description,
                            meta.url,
                            meta.status,
                            language,
                            body,
                        ),
                    )
                    row_id = cursor.lastrowid
                    added += 1
                else:
                    row_id = prev[0]
                    self._conn.execute(
                        """
                        UPDATE resources SET
                            content_path = ?, source_mtime_ns = ?, content_mtime_ns = ?,
                            name = ?, type = ?, technology = ?, category = ?, tags_json = ?,
                            description = ?, url = ?, status = ?, language = ?, content_text = ?
                        WHERE id = ?
                        """,
                        (
                            rel_content,
                            src_mtime,
                            cnt_mtime,
                            meta.name,
                            meta.type,
                            meta.technology,
                            meta.category,
                            tags_json,
                            meta.description,
                            meta.url,
                            meta.status,
                            language,
                            body,
                            row_id,
                        ),
                    )
                    self._conn.execute("DELETE FROM resources_fts WHERE rowid = ?", (row_id,))
                    updated += 1

                self._conn.execute(
                    """
                    INSERT INTO resources_fts (
                        rowid, name, tags, technology, category, description, content
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        row_id,
                        expand_for_index(meta.name),
                        expand_for_index(" ".join(meta.tags)),
                        expand_for_index(meta.technology),
                        expand_for_index(meta.category),
                        expand_for_index(meta.description),
                        expand_for_index(body),
                    ),
                )
                mutated = True

            if mutated:
                self._conn.commit()
                self._vocab_cache = None

            total = unchanged + added + updated
            return SyncStats(
                added=added,
                updated=updated,
                removed=removed,
                unchanged=unchanged,
                total=total,
            )

    def _row_to_metadata(self, row: sqlite3.Row) -> Metadata:
        content_path = (
            self.knowledge_dir / row["content_path"] if row["content_path"] else None
        )
        return Metadata(
            name=row["name"],
            type=row["type"],
            technology=row["technology"],
            category=row["category"],
            tags=json.loads(row["tags_json"]),
            description=row["description"],
            url=row["url"],
            status=row["status"],
            path=content_path,
        )

    def list_all(self) -> list[Metadata]:
        """Return all indexed resources sorted by name."""

        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM resources ORDER BY name COLLATE NOCASE ASC"
            ).fetchall()
            return [self._row_to_metadata(row) for row in rows]

    def _get_vocabulary(self) -> set[str]:
        if self._vocab_cache is not None:
            return self._vocab_cache

        vocab: set[str] = set()
        rows = self._conn.execute(
            "SELECT name, tags, technology, category, description, content FROM resources_fts"
        ).fetchall()
        for row in rows:
            for col in row:
                if col:
                    for token in col.split():
                        if len(token) >= 3:
                            vocab.add(token)
        self._vocab_cache = vocab
        return vocab

    def _merge_filters(
        self,
        parsed: ParsedQuery,
        *,
        technology: str | None,
        resource_type: str | None,
        category: str | None,
        status: str | None,
    ) -> ParsedQuery:
        merged = ParsedQuery(
            raw=parsed.raw,
            terms=list(parsed.terms),
            phrases=list(parsed.phrases),
            excluded_terms=list(parsed.excluded_terms),
            excluded_phrases=list(parsed.excluded_phrases),
            filters={k: list(v) for k, v in parsed.filters.items()},
            excluded_filters={k: list(v) for k, v in parsed.excluded_filters.items()},
        )
        extra = {
            "technology": technology,
            "type": resource_type,
            "category": category,
            "status": status,
        }
        for key, val in extra.items():
            if val and val.strip():
                norm = normalize_text(val.strip())
                bucket = merged.filters.setdefault(key, [])
                if norm not in bucket:
                    bucket.append(norm)
        return merged

    def _build_sql_filter_clause(self, parsed: ParsedQuery) -> tuple[str, list[str]]:
        clauses: list[str] = []
        params: list[str] = []

        for field_name, col in (
            ("technology", "r.technology"),
            ("type", "r.type"),
            ("status", "r.status"),
            ("language", "r.language"),
        ):
            pos = parsed.filters.get(field_name)
            if pos:
                placeholders = ", ".join("?" for _ in pos)
                clauses.append(f"LOWER(COALESCE({col}, '')) IN ({placeholders})")
                params.extend(pos)
            neg = parsed.excluded_filters.get(field_name)
            if neg:
                placeholders = ", ".join("?" for _ in neg)
                clauses.append(f"LOWER(COALESCE({col}, '')) NOT IN ({placeholders})")
                params.extend(neg)

        where_sql = " AND ".join(clauses) if clauses else "1=1"
        return where_sql, params

    def _build_fts_match(
        self,
        terms: list[str],
        phrases: list[str],
        *,
        term_expansions: dict[str, list[str]] | None = None,
    ) -> str:
        parts: list[str] = []
        for phrase in phrases:
            parts.append(f'"{phrase}"')

        for term in terms:
            if term_expansions and term in term_expansions:
                alts = term_expansions[term]
                if len(alts) == 1:
                    parts.append(f'"{alts[0]}"*')
                else:
                    joined = " OR ".join(f'"{alt}"*' for alt in alts)
                    parts.append(f"({joined})")
            else:
                parts.append(f'"{term}"*')

        return " AND ".join(parts)

    def _row_excluded(self, row: sqlite3.Row, parsed: ParsedQuery) -> bool:
        if not parsed.excluded_terms and not parsed.excluded_phrases:
            return False

        raw_blob = normalize_text(
            " ".join(
                part
                for part in (
                    row["name"],
                    " ".join(json.loads(row["tags_json"])),
                    row["technology"],
                    row["category"],
                    row["description"],
                    row["content_text"],
                )
                if part
            )
        )
        expanded_blob = expand_for_index(raw_blob)
        tokens = set(expanded_blob.split())

        for term in parsed.excluded_terms:
            if term in tokens or term in raw_blob:
                return True
        for phrase in parsed.excluded_phrases:
            if phrase in raw_blob or phrase in expanded_blob:
                return True
        return False

    def _detect_matched_fields(
        self,
        meta: Metadata,
        content_text: str,
        terms: list[str],
        phrases: list[str],
    ) -> tuple[list[str], float]:
        """Identify which fields matched and compute precision re-ranking bonus."""

        name_norm = normalize_text(meta.name)
        name_tokens = set(tokenize_text(meta.name))
        tags_norm = [normalize_text(t) for t in meta.tags]
        tags_exact = set(tags_norm)
        tags_tokens = set(tokenize_text(" ".join(meta.tags)))
        tech_norm = normalize_text(meta.technology)
        cat_norm = normalize_text(meta.category)
        cat_tokens = set(tokenize_text(meta.category))
        desc_norm = normalize_text(meta.description)
        desc_tokens = set(tokenize_text(meta.description))
        code_norm = normalize_text(content_text)
        code_expanded = expand_for_index(content_text) if content_text else ""

        def has_term(term: str, norm_text: str, token_set: set[str]) -> tuple[bool, bool]:
            if term in token_set:
                return True, True
            if any(tok.startswith(term) for tok in token_set) or term in norm_text:
                return True, False
            return False, False

        matched_in: list[str] = []
        bonus = 0.0

        def mark(field_name: str) -> None:
            if field_name not in matched_in:
                matched_in.append(field_name)

        all_in_name = bool(terms)
        for term in terms:
            hit, exact = has_term(term, name_norm, name_tokens)
            if hit:
                mark("name")
                bonus += 18.0 if exact else 9.0
            else:
                all_in_name = False

            if term in tags_exact:
                mark("tags")
                bonus += 12.0
            else:
                hit_t, exact_t = has_term(term, " ".join(tags_norm), tags_tokens)
                if hit_t:
                    mark("tags")
                    bonus += 8.0 if exact_t else 4.0

            if term == tech_norm or tech_norm.startswith(term):
                mark("technology")
                bonus += 6.0 if term == tech_norm else 3.0

            hit_c, exact_c = has_term(term, cat_norm, cat_tokens)
            if hit_c:
                mark("category")
                bonus += 7.0 if exact_c else 3.5

            hit_d, exact_d = has_term(term, desc_norm, desc_tokens)
            if hit_d:
                mark("description")
                bonus += 3.0 if exact_d else 1.5

            if content_text and (term in code_norm or term in code_expanded):
                mark("code")
                bonus += 1.5

        for phrase in phrases:
            if phrase in name_norm or phrase in expand_for_index(meta.name):
                mark("name")
                bonus += 28.0
            if phrase in " ".join(tags_norm):
                mark("tags")
                bonus += 14.0
            if phrase in desc_norm or phrase in expand_for_index(meta.description):
                mark("description")
                bonus += 8.0
            if content_text and (phrase in code_norm or phrase in code_expanded):
                mark("code")
                bonus += 6.0

        if all_in_name and len(terms) > 1:
            bonus += 15.0

        return matched_in, bonus

    def _run_fts_query(
        self,
        parsed: ParsedQuery,
        *,
        term_expansions: dict[str, list[str]] | None = None,
        fuzzy: bool = False,
    ) -> list[SearchHit]:
        match_expr = self._build_fts_match(
            parsed.terms,
            parsed.phrases,
            term_expansions=term_expansions,
        )
        where_sql, params = self._build_sql_filter_clause(parsed)

        sql = f"""
            SELECT
                r.*,
                bm25(resources_fts, 12.0, 9.0, 6.0, 5.0, 3.0, 1.5) AS bm25_score
            FROM resources_fts
            JOIN resources r ON r.id = resources_fts.rowid
            WHERE resources_fts MATCH ? AND {where_sql}
            ORDER BY bm25_score ASC
        """
        rows = self._conn.execute(sql, [match_expr, *params]).fetchall()

        effective_terms = list(parsed.terms)
        primary_resolved_terms: list[str] = []
        for term in parsed.terms:
            if term_expansions and term in term_expansions and term_expansions[term]:
                primary_resolved_terms.append(term_expansions[term][0])
            else:
                primary_resolved_terms.append(term)
        if term_expansions:
            for alts in term_expansions.values():
                for alt in alts:
                    if alt not in effective_terms:
                        effective_terms.append(alt)

        normalized_terms_query = " ".join(primary_resolved_terms)
        scored: list[tuple[float, SearchHit]] = []

        for row in rows:
            meta = self._row_to_metadata(row)
            if not matches_filters(meta, parsed):
                continue
            if self._row_excluded(row, parsed):
                continue

            content_text = row["content_text"]
            bm25_raw = float(row["bm25_score"])
            base_score = max(1.0, -bm25_raw * 6.0)

            matched_in, precision_bonus = self._detect_matched_fields(
                meta,
                content_text,
                effective_terms,
                parsed.phrases,
            )

            name_norm = normalize_text(meta.name)
            if normalized_terms_query:
                if name_norm == normalized_terms_query:
                    precision_bonus += 180.0
                elif name_norm.startswith(normalized_terms_query):
                    precision_bonus += 55.0
                elif normalized_terms_query in name_norm:
                    precision_bonus += 30.0

            total_score = base_score + precision_bonus
            if fuzzy:
                total_score *= 0.7

            match_line: int | None = None
            match_snippet: str | None = None
            if content_text and ("code" in matched_in or not matched_in):
                match_line, match_snippet = extract_match_snippet(
                    content_text,
                    effective_terms,
                    parsed.phrases,
                )
                if match_snippet and "code" not in matched_in:
                    matched_in.append("code")

            hit = SearchHit(
                metadata=meta,
                score=max(1, round(total_score)),
                matched_in=matched_in,
                match_snippet=match_snippet,
                match_line=match_line,
                fuzzy=fuzzy,
                matched_terms=list(primary_resolved_terms) if fuzzy else list(parsed.terms),
            )
            scored.append((total_score, hit))

        scored.sort(key=lambda pair: (-pair[0], pair[1].metadata.name.casefold()))
        return [hit for _, hit in scored]

    def _run_substring_fallback(self, parsed: ParsedQuery) -> list[SearchHit]:
        """Fallback for mid-word substrings (e.g. searching 'spark' to match 'pyspark')."""

        where_sql, params = self._build_sql_filter_clause(parsed)
        rows = self._conn.execute(
            f"SELECT * FROM resources r WHERE {where_sql}",
            params,
        ).fetchall()

        scored: list[tuple[float, SearchHit]] = []
        for row in rows:
            meta = self._row_to_metadata(row)
            if not matches_filters(meta, parsed):
                continue
            if self._row_excluded(row, parsed):
                continue

            content_text = row["content_text"]
            blob = normalize_text(
                " ".join(
                    (
                        meta.name,
                        " ".join(meta.tags),
                        meta.technology,
                        meta.category,
                        meta.description,
                        content_text,
                    )
                )
            )
            if not all(term in blob for term in parsed.terms):
                continue
            if not all(phrase in blob for phrase in parsed.phrases):
                continue

            matched_in, bonus = self._detect_matched_fields(
                meta,
                content_text,
                parsed.terms,
                parsed.phrases,
            )
            score = max(1.0, bonus * 0.85)
            match_line, match_snippet = (
                extract_match_snippet(content_text, parsed.terms, parsed.phrases)
                if "code" in matched_in
                else (None, None)
            )
            scored.append(
                (
                    score,
                    SearchHit(
                        metadata=meta,
                        score=max(1, round(score)),
                        matched_in=matched_in,
                        match_snippet=match_snippet,
                        match_line=match_line,
                        fuzzy=False,
                    ),
                )
            )

        scored.sort(key=lambda pair: (-pair[0], pair[1].metadata.name.casefold()))
        return [hit for _, hit in scored]

    def search(
        self,
        query: str = "",
        *,
        technology: str | None = None,
        resource_type: str | None = None,
        category: str | None = None,
        status: str | None = None,
        limit: int | None = None,
    ) -> list[SearchHit]:
        """Search metadata and full code/markdown content with BM25, operators, and fuzzy fallback."""

        parsed = self._merge_filters(
            parse_query(query),
            technology=technology,
            resource_type=resource_type,
            category=category,
            status=status,
        )

        with self._lock:
            if not parsed.has_text_criteria:
                where_sql, params = self._build_sql_filter_clause(parsed)
                rows = self._conn.execute(
                    f"SELECT * FROM resources r WHERE {where_sql} ORDER BY r.name COLLATE NOCASE ASC",
                    params,
                ).fetchall()
                hits: list[SearchHit] = []
                for row in rows:
                    meta = self._row_to_metadata(row)
                    if not matches_filters(meta, parsed):
                        continue
                    if self._row_excluded(row, parsed):
                        continue
                    hits.append(SearchHit(metadata=meta, score=0))
                return hits[:limit] if limit is not None else hits

            hits = self._run_fts_query(parsed)

            if not hits:
                hits = self._run_substring_fallback(parsed)

            if not hits and parsed.terms and any(max_fuzzy_distance(t) > 0 for t in parsed.terms):
                vocab = self._get_vocabulary()
                expansions: dict[str, list[str]] = {}
                rebuilt_ok = True
                for term in parsed.terms:
                    if term in vocab or any(w.startswith(term) for w in vocab):
                        expansions[term] = [term]
                    else:
                        fuzzy_matches = find_fuzzy_matches(term, vocab, limit=3)
                        if not fuzzy_matches:
                            rebuilt_ok = False
                            break
                        expansions[term] = [word for _, word in fuzzy_matches]
                if rebuilt_ok and expansions:
                    hits = self._run_fts_query(
                        parsed,
                        term_expansions=expansions,
                        fuzzy=True,
                    )

            return hits[:limit] if limit is not None else hits
