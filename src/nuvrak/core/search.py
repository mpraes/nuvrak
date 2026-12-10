"""Query parsing, text normalization, fuzzy matching, and ranked search for Nuvrak."""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass, field

from nuvrak.core.metadata import Metadata

OPERATOR_ALIASES: dict[str, str] = {
    "tech": "technology",
    "technology": "technology",
    "cat": "category",
    "category": "category",
    "tag": "tag",
    "tags": "tag",
    "type": "type",
    "status": "status",
    "lang": "language",
    "language": "language",
}

_QUERY_TOKEN_RE = re.compile(
    r'(-?)(?:(tech|technology|cat|category|tag|tags|type|status|lang|language):)?'
    r'(?:"([^"]+)"|(\S+))',
    re.IGNORECASE,
)

_CAMEL_BOUNDARY_1 = re.compile(r"([a-z0-9])([A-Z])")
_CAMEL_BOUNDARY_2 = re.compile(r"([A-Z]+)([A-Z][a-z])")
_RAW_WORD_RE = re.compile(r"[A-Za-z0-9_À-ÿ-]+")
_ALNUM_TOKEN_RE = re.compile(r"[a-z0-9]+")

LANGUAGE_ALIASES: dict[str, str] = {
    "py": "python",
    "python": "python",
    "sql": "sql",
    "md": "markdown",
    "markdown": "markdown",
}


@dataclass(slots=True)
class ParsedQuery:
    """Structured representation of a user search query."""

    raw: str
    terms: list[str] = field(default_factory=list)
    phrases: list[str] = field(default_factory=list)
    excluded_terms: list[str] = field(default_factory=list)
    excluded_phrases: list[str] = field(default_factory=list)
    filters: dict[str, list[str]] = field(default_factory=dict)
    excluded_filters: dict[str, list[str]] = field(default_factory=dict)

    @property
    def has_text_criteria(self) -> bool:
        return bool(self.terms or self.phrases)

    @property
    def has_any_criteria(self) -> bool:
        return bool(
            self.terms
            or self.phrases
            or self.excluded_terms
            or self.excluded_phrases
            or self.filters
            or self.excluded_filters
        )

    @property
    def highlight_terms(self) -> list[str]:
        tokens: list[str] = []
        seen: set[str] = set()
        for phrase in self.phrases:
            if phrase and phrase not in seen:
                seen.add(phrase)
                tokens.append(phrase)
            for part in _ALNUM_TOKEN_RE.findall(phrase):
                if part not in seen:
                    seen.add(part)
                    tokens.append(part)
        for term in self.terms:
            if term and term not in seen:
                seen.add(term)
                tokens.append(term)
        return tokens


@dataclass(slots=True)
class SearchHit:
    """Rich search result with relevance score and optional code excerpt."""

    metadata: Metadata
    score: int
    matched_in: list[str] = field(default_factory=list)
    match_snippet: str | None = None
    match_line: int | None = None
    fuzzy: bool = False
    matched_terms: list[str] = field(default_factory=list)


def normalize_text(text: str) -> str:
    """Strip diacritics and casefold text for accent- and case-insensitive matching."""

    if not text:
        return ""
    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return stripped.casefold()


def split_identifier(token: str) -> list[str]:
    """Split camelCase, PascalCase, snake_case, and kebab-case tokens into normalized parts."""

    if not token:
        return []
    spaced = _CAMEL_BOUNDARY_1.sub(r"\1 \2", token)
    spaced = _CAMEL_BOUNDARY_2.sub(r"\1 \2", spaced)
    normalized = normalize_text(spaced)
    return _ALNUM_TOKEN_RE.findall(normalized)


def tokenize_text(text: str) -> list[str]:
    """Extract normalized tokens, including both joined identifiers and split parts."""

    if not text:
        return []

    tokens: list[str] = []
    for raw_word in _RAW_WORD_RE.findall(text):
        parts = split_identifier(raw_word)
        if not parts:
            continue
        joined = "".join(parts)
        tokens.append(joined)
        if len(parts) > 1:
            tokens.extend(parts)
    return tokens


def expand_for_index(text: str) -> str:
    """Expand camelCase/snake_case/kebab-case identifiers so FTS5 matches both forms."""

    if not text:
        return ""

    out: list[str] = []
    for raw_word in _RAW_WORD_RE.findall(text):
        parts = split_identifier(raw_word)
        if not parts:
            continue
        joined = "".join(parts)
        out.append(joined)
        if len(parts) > 1:
            out.extend(parts)
    return " ".join(out)


def _append_unique(target: list[str], value: str) -> None:
    if value and value not in target:
        target.append(value)


def _normalize_filter_value(field_name: str, raw_value: str) -> str:
    norm = normalize_text(raw_value).strip()
    if field_name == "language":
        return LANGUAGE_ALIASES.get(norm, norm)
    return norm


def parse_query(query: str) -> ParsedQuery:
    """Parse a raw search query into structured terms, phrases, negations, and operators."""

    parsed = ParsedQuery(raw=query.strip())
    if not parsed.raw:
        return parsed

    for match in _QUERY_TOKEN_RE.finditer(parsed.raw):
        negated = match.group(1) == "-"
        op_raw = match.group(2)
        quoted = match.group(3)
        bare = match.group(4)
        value = quoted if quoted is not None else (bare or "")

        if op_raw:
            field_name = OPERATOR_ALIASES[op_raw.lower()]
            norm_val = _normalize_filter_value(field_name, value)
            if not norm_val:
                continue
            bucket = parsed.excluded_filters if negated else parsed.filters
            values = bucket.setdefault(field_name, [])
            _append_unique(values, norm_val)
            continue

        if quoted is not None:
            phrase_parts = _ALNUM_TOKEN_RE.findall(normalize_text(quoted))
            phrase = " ".join(phrase_parts)
            if not phrase:
                continue
            if negated:
                _append_unique(parsed.excluded_phrases, phrase)
            else:
                _append_unique(parsed.phrases, phrase)
            continue

        # Bare word: split on hyphens/underscores/punctuation so delta-lake -> delta, lake
        # while preserving camelCase like withColumnRenamed -> withcolumnrenamed.
        raw_segments = re.split(r"[-_./:]+", value)
        for segment in raw_segments:
            for token in _ALNUM_TOKEN_RE.findall(normalize_text(segment)):
                if negated:
                    _append_unique(parsed.excluded_terms, token)
                else:
                    _append_unique(parsed.terms, token)

    return parsed


def max_fuzzy_distance(term: str) -> int:
    """Return allowed edit distance for a query term based on its length."""

    length = len(term)
    if length < 4:
        return 0
    if length <= 6:
        return 1
    return 2


def damerau_levenshtein(a: str, b: str, max_dist: int = 2) -> int:
    """Bounded Optimal String Alignment (Damerau-Levenshtein) distance."""

    if a == b:
        return 0
    la, lb = len(a), len(b)
    if abs(la - lb) > max_dist:
        return max_dist + 1
    if la == 0:
        return lb
    if lb == 0:
        return la

    prev2: list[int] | None = None
    prev = list(range(lb + 1))

    for i in range(1, la + 1):
        curr = [i] + [0] * lb
        ai = a[i - 1]
        row_min = i
        for j in range(1, lb + 1):
            cost = 0 if ai == b[j - 1] else 1
            val = min(
                prev[j] + 1,  # deletion
                curr[j - 1] + 1,  # insertion
                prev[j - 1] + cost,  # substitution
            )
            if (
                prev2 is not None
                and i > 1
                and j > 1
                and ai == b[j - 2]
                and a[i - 2] == b[j - 1]
            ):
                trans = prev2[j - 2] + 1
                val = min(val, trans)
            curr[j] = val
            row_min = min(row_min, val)
        if row_min > max_dist:
            return max_dist + 1
        prev2 = prev
        prev = curr

    return prev[lb]


def find_fuzzy_matches(
    term: str,
    vocabulary: set[str] | list[str],
    *,
    limit: int = 5,
) -> list[tuple[int, str]]:
    """Find closest vocabulary terms within the allowed Damerau-Levenshtein distance."""

    allowed = max_fuzzy_distance(term)
    if allowed == 0:
        return []

    term_len = len(term)
    first_char = term[0]
    candidates: list[tuple[int, int, str]] = []

    for word in vocabulary:
        if abs(len(word) - term_len) > allowed:
            continue
        dist = damerau_levenshtein(term, word, max_dist=allowed)
        if dist <= allowed:
            same_prefix = 0 if word.startswith(first_char) else 1
            candidates.append((dist, same_prefix, word))

    candidates.sort()
    return [(dist, word) for dist, _, word in candidates[:limit]]


def extract_match_snippet(
    content: str,
    terms: list[str],
    phrases: list[str] | None = None,
    *,
    max_len: int = 140,
) -> tuple[int | None, str | None]:
    """Extract the best matching line from code/markdown content as a concise preview."""

    if not content:
        return None, None

    needles = [p for p in (phrases or []) if p] + [t for t in terms if t]
    if not needles:
        return None, None

    best_score = 0
    best_line_no: int | None = None
    best_line_text: str | None = None

    for idx, raw_line in enumerate(content.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue

        norm_line = normalize_text(stripped)
        expanded_line = expand_for_index(stripped)

        line_score = 0
        for phrase in phrases or []:
            if phrase and (phrase in norm_line or phrase in expanded_line):
                line_score += 5
        for term in terms:
            if term and (term in norm_line or term in expanded_line):
                line_score += 2

        if line_score == 0:
            continue

        # Slightly prefer actual code lines over comment-only lines on a tie.
        if not stripped.startswith(("#", "--", "//", "/*", "*")):
            line_score += 1

        if line_score > best_score:
            best_score = line_score
            best_line_no = idx
            best_line_text = stripped

    if best_line_text is None:
        return None, None

    if len(best_line_text) > max_len:
        norm_best = normalize_text(best_line_text)
        first_pos = len(best_line_text)
        for needle in needles:
            pos = norm_best.find(needle)
            if 0 <= pos < first_pos:
                first_pos = pos
        if first_pos == len(best_line_text):
            first_pos = 0
        start = max(0, first_pos - max_len // 3)
        end = min(len(best_line_text), start + max_len)
        excerpt = best_line_text[start:end].strip()
        if start > 0:
            excerpt = f"…{excerpt}"
        if end < len(best_line_text):
            excerpt = f"{excerpt}…"
        best_line_text = excerpt

    return best_line_no, best_line_text


def infer_language(item: Metadata) -> str | None:
    """Infer resource language from its content path suffix."""

    if item.path is None:
        return None
    suffix = item.path.suffix.lower()
    return {
        ".py": "python",
        ".sql": "sql",
        ".md": "markdown",
    }.get(suffix)


def matches_filters(item: Metadata, parsed: ParsedQuery) -> bool:
    """Check whether a Metadata item satisfies positive and negative query operators."""

    tech = normalize_text(item.technology)
    cat = normalize_text(item.category)
    rtype = normalize_text(item.type)
    status = normalize_text(item.status)
    lang = normalize_text(infer_language(item) or "")
    tags = [normalize_text(t) for t in item.tags]
    tags_expanded = [expand_for_index(t) for t in item.tags]

    def field_matches(field_name: str, expected: str) -> bool:
        if field_name == "technology":
            return tech == expected
        if field_name == "category":
            return cat == expected or expected in cat
        if field_name == "type":
            return rtype == expected
        if field_name == "status":
            return status == expected
        if field_name == "language":
            return lang == expected
        if field_name == "tag":
            return any(
                expected == tag or expected in tag or expected in expanded
                for tag, expanded in zip(tags, tags_expanded, strict=True)
            )
        return False

    for field_name, values in parsed.filters.items():
        if not any(field_matches(field_name, val) for val in values):
            return False

    for field_name, values in parsed.excluded_filters.items():
        if any(field_matches(field_name, val) for val in values):
            return False

    return True


def _field_term_match_strength(term: str, raw_norm: str, token_set: set[str]) -> float:
    """Return match quality multiplier: exact token > prefix > substring > none."""

    if term in token_set:
        return 1.5
    if any(tok.startswith(term) for tok in token_set):
        return 1.15
    if term in raw_norm:
        return 0.75
    return 0.0


def _build_in_memory_doc(item: Metadata) -> dict:
    name_norm = normalize_text(item.name)
    tech_norm = normalize_text(item.technology)
    cat_norm = normalize_text(item.category)
    desc_norm = normalize_text(item.description)
    tags_norm = [normalize_text(tag) for tag in item.tags]
    tags_joined = " ".join(tags_norm)

    name_tokens = set(tokenize_text(item.name))
    tag_tokens = set(tokenize_text(tags_joined))
    tech_tokens = set(tokenize_text(item.technology))
    cat_tokens = set(tokenize_text(item.category))
    desc_tokens = set(tokenize_text(item.description))

    all_tokens = name_tokens | tag_tokens | tech_tokens | cat_tokens | desc_tokens
    full_norm = " ".join(
        part for part in (name_norm, tags_joined, tech_norm, cat_norm, desc_norm) if part
    )
    full_expanded = expand_for_index(
        " ".join(
            part
            for part in (
                item.name,
                " ".join(item.tags),
                item.technology,
                item.category,
                item.description,
            )
            if part
        )
    )

    return {
        "item": item,
        "fields": {
            "name": (name_norm, name_tokens, 16.0),
            "tags": (tags_joined, tag_tokens, 7.5),
            "technology": (tech_norm, tech_tokens, 6.0),
            "category": (cat_norm, cat_tokens, 5.0),
            "description": (desc_norm, desc_tokens, 2.5),
        },
        "tags_exact": set(tags_norm),
        "all_tokens": all_tokens,
        "full_norm": full_norm,
        "full_expanded": full_expanded,
    }


def _doc_matches_exclusions(doc: dict, parsed: ParsedQuery) -> bool:
    for term in parsed.excluded_terms:
        if term in doc["all_tokens"] or term in doc["full_norm"] or term in doc["full_expanded"]:
            return True
    for phrase in parsed.excluded_phrases:
        if phrase in doc["full_norm"] or phrase in doc["full_expanded"]:
            return True
    return False


def _score_in_memory_docs(
    docs: list[dict],
    parsed: ParsedQuery,
    *,
    fuzzy: bool = False,
    idf_map: dict[str, float] | None = None,
) -> list[tuple[int, Metadata]]:
    normalized_terms_query = " ".join(parsed.terms)
    results: list[tuple[float, Metadata]] = []
    idf = idf_map or {}

    for doc in docs:
        if _doc_matches_exclusions(doc, parsed):
            continue

        # Phrases must appear in at least one normalized/expanded representation.
        phrase_bonus = 0.0
        phrase_ok = True
        for phrase in parsed.phrases:
            if phrase in doc["full_norm"] or phrase in doc["full_expanded"]:
                name_norm = doc["fields"]["name"][0]
                phrase_bonus += 35.0 if phrase in name_norm else 18.0
            else:
                phrase_ok = False
                break
        if not phrase_ok:
            continue

        score = phrase_bonus
        matched_all = True

        for term in parsed.terms:
            term_idf = idf.get(term, 1.0)
            term_score = 0.0
            for field_name, (raw_norm, token_set, weight) in doc["fields"].items():
                strength = _field_term_match_strength(term, raw_norm, token_set)
                if strength > 0:
                    term_score += weight * strength * term_idf
                    if field_name == "tags" and term in doc["tags_exact"]:
                        term_score += 4.5 * term_idf

            if term_score == 0.0 and fuzzy:
                fuzzy_hits = find_fuzzy_matches(term, doc["all_tokens"], limit=1)
                if fuzzy_hits:
                    dist, matched_word = fuzzy_hits[0]
                    penalty = 0.55 if dist == 1 else 0.35
                    for _raw_norm, token_set, weight in doc["fields"].values():
                        if matched_word in token_set:
                            term_score += weight * penalty * term_idf

            if term_score == 0.0:
                matched_all = False
                break
            score += term_score

        if not matched_all:
            continue

        name_norm = doc["fields"]["name"][0]
        if normalized_terms_query:
            idf_sum = max(1.0, sum(idf.get(t, 1.0) for t in parsed.terms))
            if name_norm == normalized_terms_query:
                score += 180.0 + 25.0 * idf_sum
            elif name_norm.startswith(normalized_terms_query):
                score += 55.0 + 8.0 * idf_sum
            elif normalized_terms_query in name_norm:
                score += 35.0
            elif len(parsed.terms) > 1 and all(
                _field_term_match_strength(t, name_norm, doc["fields"]["name"][1]) > 0
                for t in parsed.terms
            ):
                score += 18.0

        if not parsed.has_text_criteria:
            # Filter-only query (e.g. "tech:pyspark cat:joins")
            score = 1.0

        if score > 0:
            results.append((score, doc["item"]))

    results.sort(key=lambda pair: (-pair[0], pair[1].name.casefold()))
    return [(max(1, round(score)), item) for score, item in results]


def search_metadata_ranked(
    metadata: list[Metadata],
    query: str,
) -> list[tuple[int, Metadata]]:
    """Search resources in memory and return results ranked by IDF-weighted relevance."""

    parsed = parse_query(query)
    if not parsed.has_any_criteria:
        return []

    filtered_items = [item for item in metadata if matches_filters(item, parsed)]
    if not filtered_items:
        return []

    docs = [_build_in_memory_doc(item) for item in filtered_items]
    total_docs = len(docs)

    idf_map: dict[str, float] = {}
    for term in parsed.terms:
        df = sum(
            1
            for doc in docs
            if term in doc["all_tokens"]
            or any(tok.startswith(term) for tok in doc["all_tokens"])
            or term in doc["full_norm"]
        )
        # Smooth BM25-style IDF in [1.0, ~3.5]
        idf_map[term] = 1.0 + math.log((total_docs + 1) / (df + 1))

    results = _score_in_memory_docs(docs, parsed, fuzzy=False, idf_map=idf_map)

    if not results and parsed.terms and any(max_fuzzy_distance(t) > 0 for t in parsed.terms):
        results = _score_in_memory_docs(docs, parsed, fuzzy=True, idf_map=idf_map)

    return results


def search_metadata(
    metadata: list[Metadata],
    query: str,
) -> list[Metadata]:
    """Search resources by query (supporting operators, phrases, negation, and fuzzy typos)."""

    return [item for _, item in search_metadata_ranked(metadata, query)]
