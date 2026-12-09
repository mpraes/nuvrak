from pathlib import Path

from nuvrak.core.loader import load_all_metadata
from nuvrak.core.reader import get_metadata


def test_get_metadata_by_name():
    metadata = load_all_metadata(Path("knowledge"))

    result = get_metadata(metadata, "PySpark SQL Functions")

    assert result is not None
    assert result.technology == "pyspark"


def test_get_metadata_not_found():
    metadata = load_all_metadata(Path("knowledge"))

    result = get_metadata(metadata, "Unknown Resource")

    assert result is None
