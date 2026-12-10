from pathlib import Path
from typing import Annotated

import typer
from rich.table import Table

from nuvrak.core.loader import load_all_metadata
from nuvrak.core.reader import get_metadata, read_content
from nuvrak.core.store import KnowledgeStore
from nuvrak.core.writer import save_cheatsheet, save_metadata, save_snippet
from nuvrak.paths import KNOWLEDGE_DIR
from nuvrak.ui import console

app = typer.Typer(
    name="nuvrak",
    help="Personal Data Engineering Toolbox.",
    no_args_is_help=False,
)


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    """Manage Nuvrak knowledge base."""

    if ctx.invoked_subcommand is None:
        from nuvrak.interactive import run_interactive

        run_interactive()


@app.command()
def serve(
    host: Annotated[
        str,
        typer.Option("--host", help="Host address to bind the web server."),
    ] = "127.0.0.1",
    port: Annotated[
        int,
        typer.Option("--port", "-p", help="Port to listen on."),
    ] = 8000,
    open_browser: Annotated[
        bool,
        typer.Option("--open/--no-open", help="Open the web UI in the default browser."),
    ] = False,
) -> None:
    """Start the local Nuvrak web server for fast search and browsing."""

    from nuvrak.web.server import serve as run_web_server

    run_web_server(
        KNOWLEDGE_DIR,
        host=host,
        port=port,
        open_browser=open_browser,
    )


@app.command()
def add() -> None:
    """Interactively register a new knowledge resource."""

    from nuvrak.core.interactive_writer import add_resource_interactive

    add_resource_interactive()
    

@app.command()
def search(
    query: str = typer.Argument(
        ...,
        help="Search query (supports tech:, cat:, tag:, type:, -exclude, and \"exact phrases\")",
    ),
    limit: Annotated[
        int | None,
        typer.Option("--limit", "-n", help="Maximum number of results to display."),
    ] = None,
) -> None:
    """Search metadata and full code/markdown content using SQLite FTS5."""

    with KnowledgeStore(KNOWLEDGE_DIR) as store:
        hits = store.search(query, limit=limit)

    if not hits:
        console.print("[yellow]No results found.[/yellow]")
        raise typer.Exit(code=0)

    is_fuzzy = any(hit.fuzzy for hit in hits)
    title = "[bold cyan]Search Results[/bold cyan]"
    if is_fuzzy:
        title += " [dim](fuzzy match)[/dim]"

    table = Table(
        title=title,
        title_justify="left",
        border_style="bright_black",
        header_style="bold white",
        show_lines=False,
    )

    table.add_column("Name", style="cyan", min_width=25)
    table.add_column("Technology", style="green")
    table.add_column("Type", style="yellow")
    table.add_column("Category", style="white")
    table.add_column("Match", style="dim", overflow="fold")

    for hit in hits:
        item = hit.metadata
        if hit.match_snippet:
            line_prefix = f"L{hit.match_line}: " if hit.match_line else ""
            match_text = f"{line_prefix}{hit.match_snippet}"
        elif hit.matched_in:
            match_text = ", ".join(hit.matched_in)
        else:
            match_text = "-"

        table.add_row(
            item.name,
            item.technology,
            item.type,
            item.category,
            match_text,
        )

    console.print(table)


@app.command()
def reindex() -> None:
    """Rebuild the local SQLite FTS5 search index from disk."""

    with KnowledgeStore(KNOWLEDGE_DIR, auto_sync=False) as store:
        stats = store.rebuild()
        db_location = store.db_path

    console.print(
        f"[green]Reindexed {stats.total} resources[/green] "
        f"[dim]({db_location})[/dim]"
    )


@app.command()
def show(
    name: str = typer.Argument(..., help="Resource name"),
) -> None:
    """Display resource metadata."""

    metadata = load_all_metadata(KNOWLEDGE_DIR)
    item = get_metadata(metadata, name)

    if item is None:
        console.print("[yellow]Resource not found.[/yellow]")
        raise typer.Exit(code=1)

    rows = [
        ("Name", item.name),
        ("Technology", item.technology),
        ("Type", item.type),
        ("Category", item.category),
        ("Status", item.status),
        ("Tags", ", ".join(item.tags)),
    ]
    if item.url:
        rows.append(("URL", item.url))

    table = Table(
        title="[bold cyan]Resource Details[/bold cyan]",
        title_justify="left",
        border_style="bright_black",
        header_style="bold white",
        show_lines=False,
    )
    table.add_column("Field", style="cyan", min_width=12)
    table.add_column("Value", overflow="fold")

    for field, value in rows:
        table.add_row(field, value)

    console.print(table)

@app.command()
def read(name: str = typer.Argument(...)) -> None:
    """Display the content of a knowledge resource."""
    metadata = load_all_metadata(KNOWLEDGE_DIR)
    resource = get_metadata(metadata, name)

    if resource is None:
        console.print(f"[red]Resource not found:[/red] {name}")
        raise typer.Exit(code=1)

    content = read_content(resource)

    if content is None:
        console.print("[yellow]No content available for this resource.[/yellow]")
        raise typer.Exit(code=1)

    from rich.syntax import Syntax

    if resource.path and resource.path.suffix in {".py", ".sql"}:
        syntax = Syntax(
            content,
            resource.path.suffix.lstrip("."),
            theme="monokai",
            line_numbers=True,
        )
        console.print(syntax)
    else:
        console.print(content)


@app.command("add-reference")
def add_reference(
    name: Annotated[str, typer.Option()],
    technology: Annotated[str, typer.Option()],
    category: Annotated[str, typer.Option()],
    url: Annotated[str, typer.Option()],
    tags: Annotated[str | None, typer.Option()] = None,
) -> None:
    """Register an external technical reference."""

    data = {
        "name": name,
        "type": "reference",
        "technology": technology,
        "category": category,
        "url": url,
        "tags": tags.split(",") if tags else [],
        "status": "collected",
    }

    try:
        path = save_metadata(KNOWLEDGE_DIR, data)
    except (ValueError, FileExistsError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc

    console.print(f"[green]Reference saved:[/green] {path}")


def _parse_tags(tags: str | None) -> list[str]:
    if not tags:
        return []
    return [tag.strip() for tag in tags.split(",") if tag.strip()]


@app.command("add-snippet")
def add_snippet(
    name: Annotated[str, typer.Option()],
    technology: Annotated[str, typer.Option()],
    category: Annotated[str, typer.Option()],
    language: Annotated[str, typer.Option()],
    tags: Annotated[str | None, typer.Option()] = None,
    description: Annotated[str, typer.Option()] = "",
    code: Annotated[str | None, typer.Option()] = None,
    file: Annotated[Path | None, typer.Option()] = None,
) -> None:
    """Register a Python or SQL code snippet."""

    if code is not None and file is not None:
        console.print("[red]Use either --code or --file, not both.[/red]")
        raise typer.Exit(code=1)

    snippet_code = code.replace("\\n", "\n") if code is not None else ""
    if file is not None:
        if not file.exists():
            console.print(f"[red]File not found:[/red] {file}")
            raise typer.Exit(code=1)
        snippet_code = file.read_text(encoding="utf-8")

    data = {
        "name": name,
        "type": "snippet",
        "technology": technology,
        "category": category,
        "tags": _parse_tags(tags),
        "description": description,
        "status": "collected",
    }

    try:
        path = save_snippet(KNOWLEDGE_DIR, data, language.lower(), code=snippet_code)
    except (ValueError, FileExistsError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc

    console.print(f"[green]Snippet saved:[/green] {path}")


@app.command("add-cheatsheet")
def add_cheatsheet(
    name: Annotated[str, typer.Option()],
    technology: Annotated[str, typer.Option()],
    category: Annotated[str, typer.Option()],
    tags: Annotated[str | None, typer.Option()] = None,
    description: Annotated[str, typer.Option()] = "",
    content: Annotated[str | None, typer.Option()] = None,
    file: Annotated[Path | None, typer.Option()] = None,
) -> None:
    """Register a code cheatsheet with optional Markdown content."""

    if content is not None and file is not None:
        console.print("[red]Use either --content or --file, not both.[/red]")
        raise typer.Exit(code=1)

    cheatsheet_content = (
        content.replace("\\n", "\n") if content is not None else None
    )
    if file is not None:
        if not file.exists():
            console.print(f"[red]File not found:[/red] {file}")
            raise typer.Exit(code=1)
        cheatsheet_content = file.read_text(encoding="utf-8")

    data = {
        "name": name,
        "type": "cheatsheet",
        "technology": technology,
        "category": category,
        "tags": _parse_tags(tags),
        "description": description,
        "status": "collected",
    }

    try:
        path = save_cheatsheet(KNOWLEDGE_DIR, data, content=cheatsheet_content)
    except (ValueError, FileExistsError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc

    console.print(f"[green]Cheatsheet saved:[/green] {path}")
