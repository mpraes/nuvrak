from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def show_banner() -> None:
    """Display the Nuvrak application banner."""

    banner = Text()
    banner.append("DATA", style="bold cyan")
    banner.append("FORGE", style="bold white")
    banner.append("\nPersonal Data Engineering Toolbox", style="dim")

    console.print(
        Panel(
            banner,
            border_style="cyan",
            padding=(1, 3),
        )
    )


def success(message: str) -> None:
    """Print a success message."""

    console.print(f"[bold green]✓[/bold green] {message}")


def error(message: str) -> None:
    """Print an error message."""

    console.print(f"[bold red]✗[/bold red] {message}")


def info(message: str) -> None:
    """Print an informational message."""

    console.print(f"[bold cyan]●[/bold cyan] {message}")


def warning(message: str) -> None:
    """Print a warning message."""

    console.print(f"[bold yellow]![/bold yellow] {message}")
