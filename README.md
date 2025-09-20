# Python02

Command-line application with beautiful output and type safety

## Framework

**Typer + Rich**

## Quick Start

### Prerequisites

- Python 3.11 or higher
- [uv](https://github.com/astral-sh/uv) package manager

### Installation

```bash
# Install dependencies
uv sync

# Activate virtual environment (optional, uv handles this automatically)
source .venv/bin/activate
```

### Running the Application


```bash
# Run CLI application
uv run python -m src.Python02.main --help

# Or install globally
uv pip install -e .
Python02 --help
```




### Development

```bash
# Run tests
uv run pytest

# Run tests with coverage
uv run pytest --cov

# Format code
uv run ruff format .

# Lint code
uv run ruff check .

# Type checking
uv run mypy src/
```

## Project Structure

```
Python02/
├── src/
│   └── Python02/
│       ├── __init__.py
│       ├── main.py          # Application entry point
│       ├── core/
│       │   ├── config.py    # Configuration management
│       │   └── logging.py   # Logging setup
│       └── utils/           # Utility functions
├── tests/
│   ├── unit/               # Unit tests
│   └── integration/        # Integration tests
├── .env.example            # Environment variables template
├── pyproject.toml          # Project configuration
└── README.md              # This file
```

## Configuration

Copy `.env.example` to `.env` and update the values:

```bash
cp .env.example .env
```

## License

MIT
