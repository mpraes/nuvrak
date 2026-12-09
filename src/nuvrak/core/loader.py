import ast
import re
from pathlib import Path

import yaml

from nuvrak.core.metadata import Metadata, validate_metadata

CONTENT_EXTENSIONS = {
    "reference": [],
    "cheatsheet": [".md"],
}


def load_metadata(path: Path) -> Metadata:
    """Load YAML metadata and associate its content file."""

    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise TypeError(f"Invalid metadata structure: {path}")

    validate_metadata(data)

    content_path = next(
        (
            path.with_suffix(extension)
            for extension in CONTENT_EXTENSIONS.get(data["type"], [])
            if path.with_suffix(extension).exists()
        ),
        None,
    )

    data["path"] = content_path

    return Metadata(**data)


def parse_python_docstring(docstring: str, technology: str) -> dict:
    """Extract snippet metadata from its Python docstring."""

    lines = docstring.strip().splitlines()

    if not lines:
        raise ValueError("Snippet docstring cannot be empty.")

    data = {
        "name": lines[0].strip(),
        "type": "snippet",
        "technology": technology,
        "tags": [],
        "status": "collected",
        "description": "",
    }

    description_lines = []

    for line in lines[1:]:
        match = re.match(
            r"^(Category|Tags|Status):\s*(.*)$",
            line.strip(),
            re.IGNORECASE,
        )

        if match:
            key, value = match.groups()
            key = key.lower()

            if key == "tags":
                data["tags"] = [tag.strip() for tag in value.split(",") if tag.strip()]
            else:
                data[key] = value.strip()
        else:
            description_lines.append(line)

    data["description"] = "\n".join(description_lines).strip()

    return data


def load_python_snippet(path: Path) -> Metadata:
    """Load a Python snippet and extract metadata without executing it."""

    source = path.read_text(encoding="utf-8")
    module = ast.parse(source, filename=str(path))
    docstring = ast.get_docstring(module)

    if not docstring:
        raise ValueError(f"Snippet has no module docstring: {path}")

    technology = path.parent.parent.name

    data = parse_python_docstring(docstring, technology)
    validate_metadata(data)

    data["path"] = path

    return Metadata(**data)


def load_all_metadata(root: Path) -> list[Metadata]:
    """Load YAML resources and Python and SQL snippets."""

    yaml_paths = sorted(
        path for path in root.rglob("*.yaml") if path.parent.name != "snippets"
    )

    snippet_paths = sorted(
        path
        for extension in ("*.py", "*.sql")
        for path in root.rglob(extension)
        if path.parent.name == "snippets"
    )

    metadata = [load_metadata(path) for path in yaml_paths]

    for path in snippet_paths:
        if path.suffix == ".py":
            metadata.append(load_python_snippet(path))
        else:
            metadata.append(load_sql_snippet(path))

    return metadata


def parse_sql_comment(docstring: str, technology: str) -> dict:
    """Extract snippet metadata from a SQL block comment."""

    lines = docstring.strip().splitlines()

    if not lines:
        raise ValueError("SQL snippet comment cannot be empty.")

    data = {
        "name": lines[0].strip(),
        "type": "snippet",
        "technology": technology,
        "tags": [],
        "status": "collected",
        "description": "",
    }

    description_lines = []

    for line in lines[1:]:
        match = re.match(
            r"^(Category|Tags|Status):\s*(.*)$",
            line.strip(),
            re.IGNORECASE,
        )

        if match:
            key, value = match.groups()
            key = key.lower()

            if key == "tags":
                data["tags"] = [tag.strip() for tag in value.split(",") if tag.strip()]
            else:
                data[key] = value.strip()
        else:
            description_lines.append(line)

    data["description"] = "\n".join(description_lines).strip()

    return data


def load_sql_snippet(path: Path) -> Metadata:
    """Load a SQL snippet and extract metadata from its block comment."""

    source = path.read_text(encoding="utf-8")

    match = re.match(
        r"\s*/\*(.*?)\*/",
        source,
        re.DOTALL,
    )

    if not match:
        raise ValueError(f"Snippet has no metadata block comment: {path}")

    technology = path.parent.parent.name

    data = parse_sql_comment(match.group(1), technology)
    validate_metadata(data)

    data["path"] = path

    return Metadata(**data)
