import questionary
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

from nuvrak.core.loader import load_all_metadata
from nuvrak.core.reader import read_content
from nuvrak.core.search import search_metadata_ranked
from nuvrak.paths import KNOWLEDGE_DIR
from nuvrak.ui import console, show_banner

NEW_SEARCH = object()


def display_resource(item) -> None:
    """Display detailed information about a knowledge resource."""

    table = Table.grid(padding=(0, 2))
    table.add_column(style="cyan")
    table.add_column()

    table.add_row("Technology", item.technology)
    table.add_row("Type", item.type)
    table.add_row("Category", item.category)
    table.add_row("Status", item.status)
    table.add_row("Tags", ", ".join(item.tags) or "-")
    table.add_row("Description", item.description or "-")

    if item.url:
        table.add_row("URL", item.url)

    console.print(
        Panel(
            table,
            title=f"[bold cyan]{item.name}[/bold cyan]",
            border_style="cyan",
        )
    )


def interactive_search() -> None:
    """Run the interactive Nuvrak knowledge search."""

    metadata = load_all_metadata(KNOWLEDGE_DIR)

    while True:
        query = questionary.text("Search (/q to quit)").ask()

        if query is None or query.strip().lower() in {"/q", "/quit"}:
            break

        if not query.strip():
            continue

        ranked_results = search_metadata_ranked(metadata, query)

        if not ranked_results:
            console.print("[yellow]No resources found.[/yellow]")
            continue

        terms = query.casefold().split()

        table = Table(
            title=f"{len(ranked_results)} resources found",
            border_style="cyan",
        )

        table.add_column("Resource", style="bold")
        table.add_column("Technology", style="cyan")
        table.add_column("Type")
        table.add_column("Relevance", justify="right")

        choices = []

        for score, item in ranked_results:
            resource_name = Text(item.name)
            resource_name.highlight_words(
                terms,
                style="bold yellow",
                case_sensitive=False,
            )

            table.add_row(
                resource_name,
                item.technology,
                item.type,
                str(score),
            )

            choices.append(
                questionary.Choice(
                    title=(
                        f"{item.name} · {item.technology} · {item.type} · {score} pts"
                    ),
                    value=item,
                )
            )

        console.print(table)

        choices.append(
            questionary.Choice(
                title="← New search",
                value=NEW_SEARCH,
            )
        )

        selected = questionary.select(
            "Select a resource",
            choices=choices,
            qmark="📚",
        ).ask()

        if selected is None or selected is NEW_SEARCH:
            continue

        display_resource(selected)

        if selected.path is not None:
            show_content = questionary.confirm(
                "View resource content?",
                default=True,
            ).ask()

            if show_content:
                display_content(selected)

        questionary.text("Press Enter to continue").ask()


def run_interactive() -> None:
    """Start the interactive Nuvrak application."""

    show_banner()
    interactive_search()

    console.print("\n[dim]Nuvrak session ended.[/dim]")


def display_content(item) -> None:
    """Display the resource content with syntax highlighting."""

    content = read_content(item)

    if content is None:
        console.print("[yellow]No content file associated with this resource.[/yellow]")
        return

    extension = item.path.suffix.lower()

    lexer = {
        ".py": "python",
        ".sql": "sql",
        ".md": "markdown",
    }.get(extension, "text")

    syntax = Syntax(
        content,
        lexer,
        theme="monokai",
        line_numbers=True,
        word_wrap=True,
    )

    console.print(
        Panel(
            syntax,
            title=f"[bold cyan]{item.name}[/bold cyan]",
            border_style="cyan",
        )
    )
