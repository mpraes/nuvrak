from pathlib import Path

from nuvrak.core.loader import load_metadata


def test_load_metadata():
    path = Path("knowledge/pyspark/references/pyspark-sql-functions.yaml")

    metadata = load_metadata(path)

    assert metadata.name == "PySpark SQL Functions"
    assert metadata.technology == "pyspark"
    assert metadata.type == "reference"
    assert "functions" in metadata.tags


import pytest

from nuvrak.core.metadata import validate_metadata


def test_missing_required_fields():
    with pytest.raises(ValueError, match="Missing required fields"):
        validate_metadata({})


def test_invalid_content_type():
    data = {
        "name": "Example",
        "type": "unknown",
        "technology": "python",
        "category": "utilities",
    }

    with pytest.raises(ValueError, match="Invalid content type"):
        validate_metadata(data)


def test_reference_without_url():
    data = {
        "name": "Example",
        "type": "reference",
        "technology": "pyspark",
        "category": "documentation",
    }

    with pytest.raises(ValueError, match="must have a URL"):
        validate_metadata(data)
