"""Comprehensive tests for Python02 cli application."""

import sys
from pathlib import Path

# Add project root to Python path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest


# CLI Tests
def test_cli_hello_command():
    """Test CLI hello command."""
    from typer.testing import CliRunner
    from src.Python02.main import app

    runner = CliRunner()
    result = runner.invoke(app, ["hello", "World"])

    assert result.exit_code == 0
    assert "Hello World" in result.stdout


def test_cli_status_command():
    """Test CLI status command."""
    from typer.testing import CliRunner
    from src.Python02.main import app

    runner = CliRunner()
    result = runner.invoke(app, ["status"])

    assert result.exit_code == 0
    assert "running" in result.stdout.lower()


# Common fixtures
@pytest.fixture
def sample_data() -> dict[str, str]:
    """Provide sample data for tests."""
    return {"test_key": "test_value", "name": "Python02", "type": "cli"}


@pytest.fixture
async def async_session():
    """Provide async session for database tests."""
    # This will be implemented if database is configured
    pass


def test_module_imports():
    """Test that all modules can be imported."""
    import sys
    from pathlib import Path

    # Add project root to Python path for imports
    project_root = Path(__file__).parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    try:
        import src.Python02

        # Test that main module has required exports based on project type
        main_module = __import__("src.Python02.main", fromlist=["*"])
        assert hasattr(main_module, "app"), "Main module should export 'app'"
        assert src.Python02.__name__ == "src.Python02"
    except ImportError as e:
        pytest.fail(f"Import failed: {e}")
    except Exception as e:
        pytest.fail(f"Unexpected error: {e}")
