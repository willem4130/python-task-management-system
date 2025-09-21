"""Task Management System CLI application."""

import typer
from rich.console import Console
import asyncio
import webbrowser

try:
    # Try relative imports first (for installed package)
    from .core.config import settings
    from .commands.tasks import app as task_app
except ImportError:
    # Fallback to absolute imports (for development)
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from .core.config import settings
    from .commands.tasks import app as task_app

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


@app.command()
def serve(
    host: str = typer.Option(settings.api_host, "--host", "-h", help="Host to bind to"),
    port: int = typer.Option(settings.api_port, "--port", "-p", help="Port to bind to"),
    open_browser: bool = typer.Option(
        True, "--open/--no-open", help="Open browser automatically"
    ),
    reload: bool = typer.Option(
        False, "--reload", "-r", help="Enable auto-reload for development"
    ),
) -> None:
    """Start the web UI server with FastAPI."""
    console.print("🚀 Starting Task Management System Web UI...", style="bold blue")

    # Initialize database tables if needed
    async def init_db():
        from .database.session import db_manager

        await db_manager.create_tables()
        console.print("✅ Database initialized", style="green")

    asyncio.run(init_db())

    # Open browser if requested
    if open_browser:
        import threading

        def open_browser_delayed():
            import time

            time.sleep(1.5)  # Wait for server to start
            webbrowser.open(f"http://{host}:{port}")

        threading.Thread(target=open_browser_delayed, daemon=True).start()
        console.print(f"🌐 Opening browser at http://{host}:{port}", style="cyan")

    # Start the server
    console.print(f"📡 Server running at http://{host}:{port}", style="bold green")
    console.print(f"📚 API documentation at http://{host}:{port}/api/docs", style="dim")
    console.print("\nPress CTRL+C to stop the server", style="dim")

    import uvicorn

    uvicorn.run(
        "Python02.api:app", host=host, port=port, reload=reload, log_level="info"
    )


def main():
    """Entry point for the CLI application."""
    app()


if __name__ == "__main__":
    main()
