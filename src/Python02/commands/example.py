"""Example CLI commands."""

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Example commands")
console = Console()


@app.command()
def list_items() -> None:
    """List example items."""
    table = Table(title="Example Items")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Status")

    table.add_row("1", "Example Item", "✅ Active")
    table.add_row("2", "Another Item", "⏸️ Pending")

    console.print(table)


@app.command()
def create_item(name: str) -> None:
    """Create a new item."""
    console.print(f"✅ Created item: {name}", style="bold green")
