from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

ContentType = Literal["snippet", "reference", "cheatsheet"]


@dataclass(slots=True)
class Metadata:
    """Representa os metadados de um recurso armazenado no Nuvrak."""

    name: str
    type: ContentType
    technology: str
    category: str
    tags: list[str] = field(default_factory=list)
    description: str = ""
    url: str | None = None
    status: str = "collected"
    path: Path | None = None


VALID_TYPES = {"snippet", "reference", "cheatsheet"}

VALID_STATUSES = {
    "collected",
    "reviewed",
    "adapted",
    "tested",
    "deprecated",
}


def validate_metadata(data: dict) -> None:
    """Valida a estrutura e os valores dos metadados."""

    required_fields = {
        "name",
        "type",
        "technology",
        "category",
    }

    missing = required_fields - data.keys()

    if missing:
        raise ValueError(f"Missing required fields: {', '.join(sorted(missing))}")

    if data["type"] not in VALID_TYPES:
        raise ValueError(f"Invalid content type: {data['type']}")

    if data.get("status", "collected") not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {data['status']}")

    if not isinstance(data.get("tags", []), list):
        raise TypeError("Tags must be a list")

    if data["type"] == "reference" and not data.get("url"):
        raise ValueError("References must have a URL")
