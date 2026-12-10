"""Knowledge index backed by Nuvrak's incremental SQLite FTS5 store."""

from __future__ import annotations

import threading
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from nuvrak.core.metadata import Metadata
from nuvrak.core.reader import read_content
from nuvrak.core.search import SearchHit, parse_query
from nuvrak.core.store import KnowledgeStore
from nuvrak.core.writer import generate_slug
from nuvrak.web.highlighting import (
    get_language_for_suffix,
    highlight_code,
    render_markdown,
    strip_snippet_header,
)


@dataclass(slots=True)
class IndexedResource:
    """A knowledge resource with its stable web identifier."""

    resource_id: str
    metadata: Metadata
    relative_path: str | None


class KnowledgeIndex:
    """Thread-safe knowledge index backed by SQLite FTS5 and cached rendered details."""

    def __init__(
        self,
        knowledge_dir: Path,
        *,
        db_path: Path | str | None = None,
    ) -> None:
        self._knowledge_dir = knowledge_dir
        self._lock = threading.RLock()
        self._store = KnowledgeStore(knowledge_dir, db_path=db_path, auto_sync=False)
        self._items: list[IndexedResource] = []
        self._by_id: dict[str, IndexedResource] = {}
        self._by_identity: dict[tuple[str, str, str, str | None], IndexedResource] = {}
        self._detail_cache: dict[str, tuple[int | None, dict]] = {}
        self.reload()

    def close(self) -> None:
        """Close the underlying SQLite connection."""

        with self._lock:
            self._store.close()

    @property
    def count(self) -> int:
        with self._lock:
            return len(self._items)

    def _identity_key(self, item: Metadata) -> tuple[str, str, str, str | None]:
        return (
            item.name,
            item.technology,
            item.type,
            self._relative_path(item.path),
        )

    def reload(self) -> int:
        """Incrementally sync the SQLite FTS5 index and refresh resource mappings."""

        with self._lock:
            self._store.sync()
            metadata_list = self._store.list_all()

            indexed: list[IndexedResource] = []
            by_id: dict[str, IndexedResource] = {}
            by_identity: dict[tuple[str, str, str, str | None], IndexedResource] = {}
            used_ids: set[str] = set()

            for item in metadata_list:
                base_id = self._make_base_id(item)
                resource_id = base_id
                suffix_num = 2
                while resource_id in used_ids:
                    resource_id = f"{base_id}-{suffix_num}"
                    suffix_num += 1
                used_ids.add(resource_id)

                rel_path = self._relative_path(item.path)
                entry = IndexedResource(
                    resource_id=resource_id,
                    metadata=item,
                    relative_path=rel_path,
                )
                indexed.append(entry)
                by_id[resource_id] = entry
                by_identity[self._identity_key(item)] = entry

            indexed.sort(key=lambda entry: entry.metadata.name.casefold())

            self._items = indexed
            self._by_id = by_id
            self._by_identity = by_identity
            self._detail_cache.clear()
            return len(self._items)

    def _make_base_id(self, item: Metadata) -> str:
        tech_slug = generate_slug(item.technology) or "unknown"
        type_slug = generate_slug(item.type) or "resource"
        name_slug = generate_slug(item.name) or "item"
        return f"{tech_slug}--{type_slug}--{name_slug}"

    def _relative_path(self, path: Path | None) -> str | None:
        if path is None:
            return None
        try:
            return path.relative_to(self._knowledge_dir).as_posix()
        except ValueError:
            return path.name

    def _serialize_summary(
        self,
        entry: IndexedResource,
        hit: SearchHit | None = None,
    ) -> dict:
        item = entry.metadata
        language = get_language_for_suffix(item.path.suffix) if item.path else None
        payload = {
            "id": entry.resource_id,
            "name": item.name,
            "type": item.type,
            "technology": item.technology,
            "category": item.category,
            "tags": list(item.tags),
            "description": item.description,
            "url": item.url,
            "status": item.status,
            "language": language,
            "has_content": item.path is not None and item.path.exists(),
            "file_path": entry.relative_path,
        }
        if hit is not None:
            if hit.score > 0:
                payload["score"] = hit.score
            if hit.matched_in:
                payload["matched_in"] = hit.matched_in
            if hit.match_snippet:
                payload["match_snippet"] = hit.match_snippet
                payload["match_line"] = hit.match_line
            if hit.fuzzy:
                payload["fuzzy"] = True
        return payload

    def _compute_facets_from_items(self, items: list[Metadata]) -> dict:
        technologies = Counter(item.technology for item in items)
        types = Counter(item.type for item in items)
        categories = Counter(item.category for item in items)
        statuses = Counter(item.status for item in items)

        return {
            "technologies": [
                {"value": key, "count": count}
                for key, count in sorted(technologies.items(), key=lambda pair: (-pair[1], pair[0]))
            ],
            "types": [
                {"value": key, "count": count}
                for key, count in sorted(types.items(), key=lambda pair: (-pair[1], pair[0]))
            ],
            "categories": [
                {"value": key, "count": count}
                for key, count in sorted(categories.items(), key=lambda pair: (pair[0], -pair[1]))
            ],
            "statuses": [
                {"value": key, "count": count}
                for key, count in sorted(statuses.items(), key=lambda pair: (-pair[1], pair[0]))
            ],
        }

    def get_facets(self) -> dict:
        """Compute available facet values and counts across all indexed resources."""

        with self._lock:
            items = [entry.metadata for entry in self._items]

        return self._compute_facets_from_items(items)

    def _get_related_resources(self, target: IndexedResource, *, limit: int = 6) -> list[dict]:
        """Find complementary resources sharing tags, technology, or category."""

        meta = target.metadata
        target_tags = {t.casefold() for t in meta.tags if t}
        target_tech = meta.technology.casefold()
        target_cat = meta.category.casefold()
        target_type = meta.type

        scored: list[tuple[float, IndexedResource]] = []
        for entry in self._items:
            if entry.resource_id == target.resource_id:
                continue
            other = entry.metadata
            score = 0.0
            other_tags = {t.casefold() for t in other.tags if t}
            shared_tags = target_tags & other_tags
            score += len(shared_tags) * 4.0

            if other.technology.casefold() == target_tech:
                score += 2.0
            if other.category.casefold() == target_cat:
                score += 3.0

            if score <= 2.0:
                continue

            # Small diversity boost for complementary types (e.g., reference/cheatsheet for a snippet)
            if other.type != target_type and (shared_tags or other.category.casefold() == target_cat):
                score += 2.5

            scored.append((score, entry))

        scored.sort(key=lambda pair: (-pair[0], pair[1].metadata.name.casefold()))
        return [
            {
                "id": entry.resource_id,
                "name": entry.metadata.name,
                "type": entry.metadata.type,
                "technology": entry.metadata.technology,
                "category": entry.metadata.category,
            }
            for _, entry in scored[:limit]
        ]

    def list_all(self) -> dict:
        """Return the complete catalog with facets for browsing."""

        with self._lock:
            items = [self._serialize_summary(entry) for entry in self._items]
            facets = self.get_facets()

        return {
            "total": len(items),
            "facets": facets,
            "items": items,
        }

    def search(
        self,
        query: str = "",
        *,
        technology: str | None = None,
        resource_type: str | None = None,
        category: str | None = None,
        status: str | None = None,
    ) -> dict:
        """Search metadata and full code content using the SQLite FTS5 store."""

        t0 = time.perf_counter()
        cleaned_query = query.strip()
        parsed = parse_query(cleaned_query)

        with self._lock:
            hits = self._store.search(
                cleaned_query,
                technology=technology,
                resource_type=resource_type,
                category=category,
                status=status,
            )

            # Reactive facets: compute facet counts across the query results without each facet's own filter
            base_hits = (
                self._store.search(cleaned_query)
                if any((technology, resource_type, category, status))
                else hits
            )
            base_metas = [hit.metadata for hit in base_hits]

            tech_cf = technology.strip().casefold() if technology else None
            type_cf = resource_type.strip().casefold() if resource_type else None
            cat_cf = category.strip().casefold() if category else None
            status_cf = status.strip().casefold() if status else None

            def _filter_metas(
                *,
                ignore: str,
            ) -> list[Metadata]:
                out: list[Metadata] = []
                for m in base_metas:
                    if ignore != "technology" and tech_cf and m.technology.casefold() != tech_cf:
                        continue
                    if ignore != "type" and type_cf and m.type.casefold() != type_cf:
                        continue
                    if ignore != "category" and cat_cf and m.category.casefold() != cat_cf:
                        continue
                    if ignore != "status" and status_cf and m.status.casefold() != status_cf:
                        continue
                    out.append(m)
                return out

            reactive_facets = {
                "technologies": self._compute_facets_from_items(_filter_metas(ignore="technology"))[
                    "technologies"
                ],
                "types": self._compute_facets_from_items(_filter_metas(ignore="type"))["types"],
                "categories": self._compute_facets_from_items(_filter_metas(ignore="category"))[
                    "categories"
                ],
                "statuses": self._compute_facets_from_items(_filter_metas(ignore="status"))[
                    "statuses"
                ],
            }

            results: list[dict] = []
            highlight_terms = list(parsed.highlight_terms)
            for hit in hits:
                for term in hit.matched_terms:
                    if term and term not in highlight_terms:
                        highlight_terms.append(term)
                entry = self._by_identity.get(self._identity_key(hit.metadata))
                if entry is not None:
                    results.append(self._serialize_summary(entry, hit=hit))

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 3)

        return {
            "query": cleaned_query,
            "terms": highlight_terms,
            "fuzzy": any(hit.fuzzy for hit in hits),
            "total": len(results),
            "elapsed_ms": elapsed_ms,
            "facets": reactive_facets,
            "items": results,
        }

    def get_detail(self, resource_id: str) -> dict | None:
        """Return full resource metadata plus formatted, syntax-highlighted content."""

        with self._lock:
            entry = self._by_id.get(resource_id)

        if entry is None:
            return None

        item = entry.metadata
        current_mtime: int | None = None
        if item.path is not None and item.path.exists():
            current_mtime = item.path.stat().st_mtime_ns

        with self._lock:
            cached = self._detail_cache.get(resource_id)
            if cached is not None and cached[0] == current_mtime:
                return cached[1]

        payload = self._serialize_summary(entry)
        raw_content = read_content(item)

        if raw_content is None:
            payload.update(
                {
                    "raw_content": None,
                    "code": None,
                    "code_html": None,
                    "raw_html": None,
                    "markdown_html": None,
                    "has_stripped_header": False,
                    "line_count": 0,
                }
            )
        else:
            suffix = item.path.suffix.lower() if item.path else ""
            language = get_language_for_suffix(suffix)

            if suffix == ".md":
                markdown_html = render_markdown(raw_content)
                raw_html = highlight_code(raw_content, "markdown", line_numbers=True)
                payload.update(
                    {
                        "raw_content": raw_content,
                        "code": raw_content,
                        "code_html": raw_html,
                        "raw_html": raw_html,
                        "markdown_html": markdown_html,
                        "has_stripped_header": False,
                        "line_count": len(raw_content.splitlines()),
                    }
                )
            else:
                code = strip_snippet_header(raw_content, suffix)
                has_stripped_header = code != raw_content
                code_html = highlight_code(code, language, line_numbers=True) if code else ""
                raw_html = highlight_code(raw_content, language, line_numbers=True)
                payload.update(
                    {
                        "raw_content": raw_content,
                        "code": code,
                        "code_html": code_html,
                        "raw_html": raw_html,
                        "markdown_html": None,
                        "has_stripped_header": has_stripped_header,
                        "line_count": len(code.splitlines()) if code else 0,
                    }
                )

        with self._lock:
            payload["related"] = self._get_related_resources(entry)
            self._detail_cache[resource_id] = (current_mtime, payload)

        return payload
