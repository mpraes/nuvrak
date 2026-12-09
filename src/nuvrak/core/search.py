import re

from nuvrak.core.metadata import Metadata


def _calculate_score(item: Metadata, query: str, terms: list[str]) -> int:
    """Calculate resource relevance based on matching fields."""

    name = item.name.casefold()
    technology = item.technology.casefold()
    category = item.category.casefold()
    description = item.description.casefold()
    tags = [tag.casefold() for tag in item.tags]

    fields = {
        "name": (name, 10),
        "tags": (" ".join(tags), 8),
        "technology": (technology, 6),
        "category": (category, 5),
        "description": (description, 2),
    }

    # Require every search term to match at least one field.
    if not all(any(term in value for value, _ in fields.values()) for term in terms):
        return 0

    score = 0

    for term in terms:
        for value, weight in fields.values():
            if term in value:
                score += weight

    if query in name:
        score += 30

    if name == query:
        score += 50

    return score


def search_metadata_ranked(
    metadata: list[Metadata],
    query: str,
) -> list[tuple[int, Metadata]]:
    """Search resources and return results ranked by relevance."""

    normalized_query = query.strip().casefold()

    if not normalized_query:
        return []

    terms = list(dict.fromkeys(re.findall(r"\w+", normalized_query)))

    if not terms:
        return []

    results = []

    for item in metadata:
        score = _calculate_score(item, normalized_query, terms)

        if score > 0:
            results.append((score, item))

    results.sort(key=lambda result: (-result[0], result[1].name.casefold()))

    return results


def search_metadata(
    metadata: list[Metadata],
    query: str,
) -> list[Metadata]:
    """Search resources by multiple terms and rank by relevance."""

    return [item for _, item in search_metadata_ranked(metadata, query)]
