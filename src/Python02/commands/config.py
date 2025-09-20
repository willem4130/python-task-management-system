"""Configuration management CLI commands."""

import typer
from rich.console import Console
from rich.table import Table
from typing import Optional
from pathlib import Path
from rich.prompt import Confirm
import yaml
import os
from src.Python02.core.config import settings

app = typer.Typer(help="Configuration management")
console = Console()


@app.command("show")
def show_config(
    config_key: Optional[str] = typer.Argument(
        None, help="Specific config key to show"
    ),
) -> None:
    """Show current configuration."""

    if config_key:
        # Show specific key
        if hasattr(settings, config_key):
            value = getattr(settings, config_key)
            console.print(f"{config_key}: {value}")
        else:
            console.print(f"❌ Configuration key '{config_key}' not found", style="red")
            raise typer.Exit(1)
    else:
        # Show all configuration
        table = Table(title="Current Configuration")
        table.add_column("Setting", style="cyan")
        table.add_column("Value")
        table.add_column("Source", style="dim")

        config_dict = settings.dict()
        for setting_key, value in config_dict.items():
            # Hide sensitive values
            if (
                "key" in setting_key.lower()
                or "secret" in setting_key.lower()
                or "password" in setting_key.lower()
            ):
                display_value = "***" if value else "Not set"
            else:
                display_value = str(value)

            source = "Environment" if setting_key.upper() in os.environ else "Default"
            table.add_row(setting_key, display_value, source)

        console.print(table)


@app.command("set")
def set_config(
    key: str = typer.Argument(..., help="Configuration key"),
    value: str = typer.Argument(..., help="Configuration value"),
) -> None:
    """Set a configuration value."""

    config_file = Path.home() / ".Python02" / "config.yaml"
    config_file.parent.mkdir(exist_ok=True)

    # Load existing config
    if config_file.exists():
        with open(config_file, "r") as f:
            config = yaml.safe_load(f) or {}
    else:
        config = {}

    # Update config
    config[key] = value

    # Save config
    with open(config_file, "w") as f:
        yaml.dump(config, f, default_flow_style=False)

    console.print(f"✅ Set {key} = {value}", style="green")
    console.print(f"Config saved to: {config_file}", style="dim")


@app.command("reset")
def reset_config(
    confirm: bool = typer.Option(False, "--yes", help="Skip confirmation prompt"),
) -> None:
    """Reset configuration to defaults."""

    if not confirm and not Confirm.ask(
        "Are you sure you want to reset all configuration?"
    ):
        console.print("❌ Configuration reset cancelled", style="yellow")
        return

    config_file = Path.home() / ".Python02" / "config.yaml"

    if config_file.exists():
        config_file.unlink()
        console.print("✅ Configuration reset to defaults", style="green")
    else:
        console.print("ℹ️ No custom configuration found", style="blue")
