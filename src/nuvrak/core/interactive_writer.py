import questionary

from nuvrak.core.writer import save_metadata, save_snippet
from nuvrak.paths import KNOWLEDGE_DIR
from nuvrak.ui import console

TECHNOLOGIES = ["python", "pyspark", "sql", "databricks"]

CATEGORIES_BY_TECHNOLOGY = {
    "python": [
        "data-structures",
        "functions",
        "file-io",
        "error-handling",
        "performance",
    ],
    "pyspark": [
        "dataframe",
        "joins",
        "window-functions",
        "transformations",
        "aggregations",
        "performance",
    ],
    "sql": [
        "querying",
        "joins",
        "window-functions",
        "cte",
        "data-modeling",
        "performance",
    ],
    "databricks": [
        "delta-lake",
        "jobs",
        "workflows",
        "unity-catalog",
        "optimization",
    ],
}


def _ask_common_metadata() -> dict | None:
    """Collect common metadata fields for a new resource."""

    name = questionary.text("Resource name:").ask()
    if name is None or not name.strip():
        return None

    technology = questionary.select(
        "Technology:",
        choices=TECHNOLOGIES,
    ).ask()
    if technology is None:
        return None

    category = questionary.select(
        "Category:",
        choices=CATEGORIES_BY_TECHNOLOGY[technology],
    ).ask()

    if category is None:
        return None

    tags = questionary.text("Tags (comma-separated):").ask()
    if tags is None:
        return None

    description = questionary.text("Description:").ask()
    if description is None:
        return None

    return {
        "name": name.strip(),
        "technology": technology,
        "category": category.strip(),
        "tags": [tag.strip() for tag in tags.split(",") if tag.strip()],
        "description": description.strip(),
        "status": "collected",
    }


def add_reference_interactive() -> None:
    """Interactively collect and save an external reference."""

    console.print("\n[bold cyan]New Reference[/bold cyan]\n")

    data = _ask_common_metadata()
    if data is None:
        console.print("[yellow]Registration cancelled.[/yellow]")
        return

    url = questionary.text(
        "URL:",
        validate=lambda value: (
            value.startswith(("https://", "http://"))
            or "Enter a valid HTTP or HTTPS URL."
        ),
    ).ask()

    if url is None:
        return

    data.update(type="reference", url=url.strip())

    try:
        path = save_metadata(KNOWLEDGE_DIR, data)
    except (ValueError, FileExistsError) as exc:
        console.print(f"[red]{exc}[/red]")
        return

    console.print(f"\n[green]Reference saved:[/green] {path}")


def add_snippet_interactive(language: str) -> None:
    """Interactively collect and save a Python or SQL snippet."""

    console.print(f"\n[bold cyan]New {language.upper()} Snippet[/bold cyan]\n")

    data = _ask_common_metadata()
    if data is None:
        console.print("[yellow]Registration cancelled.[/yellow]")
        return

    try:
        path = save_snippet(KNOWLEDGE_DIR, data, language)
    except (ValueError, FileExistsError) as exc:
        console.print(f"[red]{exc}[/red]")
        return

    console.print(f"\n[green]Snippet created:[/green] {path}")
    console.print("[dim]You can now edit the file and add your code.[/dim]")


def add_resource_interactive() -> None:
    """Show the resource type menu and start the selected workflow."""

    resource_type = questionary.select(
        "What would you like to add?",
        choices=[
            questionary.Choice("Reference", value="reference"),
            questionary.Choice("Python snippet", value="python"),
            questionary.Choice("SQL snippet", value="sql"),
        ],
    ).ask()

    if resource_type is None:
        return

    if resource_type == "reference":
        add_reference_interactive()
    else:
        add_snippet_interactive(resource_type)
