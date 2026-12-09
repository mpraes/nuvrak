from nuvrak.core.metadata import Metadata


def get_metadata(
    metadata: list[Metadata],
    name: str,
) -> Metadata | None:
    """Recupera um recurso pelo nome exato."""

    return next(
        (item for item in metadata if item.name.casefold() == name.strip().casefold()),
        None,
    )


def read_content(metadata: Metadata) -> str | None:
    """Read the content associated with a metadata resource."""

    if metadata.path is None or not metadata.path.exists():
        return None

    return metadata.path.read_text(encoding="utf-8")
