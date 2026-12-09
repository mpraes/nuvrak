import re
import unicodedata
from pathlib import Path

import yaml

from nuvrak.core.metadata import validate_metadata


def generate_slug(value: str) -> str:
    """Converte um nome em identificador seguro para arquivos."""

    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii")

    slug = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_value)

    return slug.strip("-").lower()


def save_metadata(root: Path, data: dict) -> Path:
    """Valida e salva os metadados de um recurso em YAML."""

    validate_metadata(data)

    technology = data["technology"].lower()
    filename = f"{generate_slug(data['name'])}.yaml"

    output_dir = root / technology / "references"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / filename

    if output_path.exists():
        raise FileExistsError(f"Resource already exists: {output_path}")

    with output_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(
            data,
            file,
            allow_unicode=True,
            sort_keys=False,
        )

    return output_path


def save_snippet(root: Path, data: dict, language: str) -> Path:
    """Validate and save a Python or SQL snippet with embedded metadata."""

    if language not in {"python", "sql"}:
        raise ValueError(f"Unsupported snippet language: {language}")

    data["type"] = "snippet"
    validate_metadata(data)

    technology = data["technology"].lower()
    filename = f"{generate_slug(data['name'])}.{ 'py' if language == 'python' else 'sql' }"

    output_dir = root / technology / "snippets"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / filename

    if output_path.exists():
        raise FileExistsError(f"Snippet already exists: {output_path}")

    tags = ", ".join(data.get("tags", []))
    description = data.get("description", "")

    header = (
        f"{data['name']}\n\n"
        f"Category: {data['category']}\n"
        f"Tags: {tags}\n"
        f"Status: {data.get('status', 'collected')}\n\n"
        f"{description}\n"
    )

    if language == "python":
        content = f'"""\n{header}"""\n\n'
    else:
        content = f"/*\n{header}*/\n\n"

    output_path.write_text(content, encoding="utf-8")
    return output_path

