"""Python02 CLI application."""

import sys
from pathlib import Path

# Add project root to Python path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import typer
from rich.console import Console
from src.Python02.core.config import settings
from src.Python02.commands.tasks import app as task_app

app = typer.Typer(
    name="Python02",
    help="Task Management System - Command-line application with beautiful output and type safety",
    add_completion=False,
)
console = Console()

# Add task commands
app.add_typer(task_app, name="task")


@app.command()
def hello(name: str = typer.Argument("World", help="Name to greet")) -> None:
    """Greet someone."""
    console.print(f"Hello {name}! 👋", style="bold green")


@app.command()
def status() -> None:
    """Show application status."""
    console.print("✅ Python02 is running!", style="bold green")
    console.print(f"Config: {settings.config_file}", style="dim")


if __name__ == "__main__":
    app()
