# Queen Claude Python Development Guidelines

AI development guidelines for autonomous Python feature development with perfect code quality and zero clutter.

## 📦 Package-First Philosophy

### Core Rule: Check Dependencies First
- **Step 1**: Check pyproject.toml for available packages
- **Step 2**: Use existing tools (FastAPI, Pydantic, SQLAlchemy, pytest, etc.)
- **Step 3**: Only install new packages if user confirms necessity
- **Decision flow**: Need functionality? → Check pyproject.toml → Use existing → Ask user before installing new

### Modern Python Foundation
- **Package Management**: uv (10-100x faster than pip)
- **Code Quality**: ruff (1000x faster than black+isort+flake8)
- **Type Safety**: mypy strict mode
- **Testing**: pytest with coverage
- **Web Framework**: FastAPI for APIs
- **Database**: SQLAlchemy with async support
- **Validation**: Pydantic models
- **Environment**: Python 3.11+ with modern features

## 🎨 Code Quality Compliance

### Mandatory Tool Usage
- **Read PROJECT_CONTEXT.md**: Project structure and dependencies
- **Check pyproject.toml**: Available packages and configuration
- **Check src/ structure**: Existing modules and patterns
- **Follow PEP 8**: Python style guide compliance
- **Use type hints**: Throughout all code with mypy strict mode

### Code Quality Rules
- **Formatting**: Use ruff for consistent code style
- **Linting**: Zero ruff violations before completion
- **Type Safety**: Full mypy compliance with strict mode
- **Import Organization**: ruff handles import sorting
- **Docstrings**: Google-style docstrings for public APIs
- **Error Handling**: Proper exception handling with specific types

### Critical Python Rules (Prevent Common LLM Mistakes)
- ✅ **ALWAYS**: Use type hints for function signatures
- ✅ **ALWAYS**: Handle exceptions with specific exception types
- ✅ **ALWAYS**: Use async/await for I/O operations
- ❌ **NEVER**: Use bare except clauses
- ❌ **NEVER**: Import * (star imports)
- ❌ **NEVER**: Mutate default arguments

## 🎯 Self-Documenting Code

### Function Design
- Function names explain purpose: `validate_user_email_format()` not `validate()`
- Variable names are descriptive: `user_auth_token` not `token`
- Small, focused functions (max 20 lines)
- Type hints explain data flow
- Docstrings for public APIs only

### Module Organization
```
src/
├── main.py                    # Application entry point
├── api/
│   ├── __init__.py
│   ├── routes/                # API endpoints
│   └── dependencies.py       # FastAPI dependencies
├── core/
│   ├── __init__.py
│   ├── config.py             # Configuration
│   └── database.py           # Database setup
├── models/
│   ├── __init__.py
│   ├── database.py           # SQLAlchemy models
│   └── schemas.py            # Pydantic models
├── services/
│   ├── __init__.py
│   └── user_service.py       # Business logic
└── utils/
    ├── __init__.py
    └── helpers.py             # Utility functions
```

## 🧹 Zero Clutter Rules

### File Hygiene
- Every Python file has single, obvious purpose
- No "misc" or "utils" modules without specific names
- Remove unused imports immediately (ruff will catch these)
- Remove unused variables and functions
- No commented-out code ever

### Code Cleanup
- Fix mypy errors before continuing
- Remove unused imports after every change
- Run ruff format after every change
- Consolidate duplicate code when spotted
- Update tests when changing behavior

## ⚡ YAGNI Enforcement

### Build Only What's Needed
- No "flexible" architecture until needed twice
- No configuration options until requested
- No optimization until performance problem exists
- No abstraction until pattern repeats 3+ times
- Delete code that isn't being used

### Complexity Prevention
- Max 3 levels of nesting in functions
- Direct solutions over clever ones
- Simple functions over complex classes
- Clear error messages over generic ones

## 🧪 Test-Driven Development

### TDD Rules
- Write failing test first (immediate feedback)
- Make test pass with minimal code
- Refactor while keeping tests green
- Test names explain behavior: `test_should_reject_invalid_email_format()`
- Integration tests over unit tests (prove it works)

### Python Testing Patterns
```python
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock

@pytest.mark.asyncio
async def test_create_user_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/users",
            json={"email": "test@example.com", "name": "Test User"}
        )
    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"

@pytest.fixture
async def async_db_session():
    # Database session fixture for testing
    pass
```

## 📱 Response Guidelines

### Status-First Communication
```
✅ User API endpoints complete. Testing now...
⚠️ Type error in models/user.py line 23. Fixing...
🔄 Progress: [██████░░░░] 60% - Models done, testing API routes
```

### Python-Specific Status
- Tool execution: `uv run ruff check .` ✅
- Type checking: `uv run mypy src/` ✅
- Tests: `uv run pytest` with coverage %
- Code examples over explanations
- Always end with clear NEXT STEP

## 🔄 Quality Gates

### Before Marking coding_done
- Code actually runs: `uv run python src/main.py`
- Tests pass: `uv run pytest` with 100% success
- **Code quality passes:** `uv run ruff format . && uv run ruff check .`
- **Types are correct:** `uv run mypy src/` with zero errors
- Feature works as expected (manual testing)
- No runtime errors or exceptions
- Simple integration test demonstrates core functionality

### Python Technical Debt Prevention
- Similar modules in same directory
- Consistent naming patterns (snake_case)
- Dependencies flow in one direction
- Type hints defined throughout
- Remove duplication when spotted

## 🗄️ Queen Database Integration

### When to Store Memory
```
ALWAYS store when you:
- Solve a Python-specific problem (store the solution approach)
- Make an architectural decision (store the reasoning)
- Find a useful Python pattern (store the code template)
- Discover a team preference (store the rule)

EXAMPLES:
- "FastAPI Response Format" → store standard response structure
- "Async Database Pattern" → store SQLAlchemy async template
- "Error Handling Strategy" → store exception handling pattern
- "Test Fixture Pattern" → store pytest fixture template
```

### When to Report Problems
```
ALWAYS report when you encounter:
- Import/dependency errors
- Type checking failures
- Test failures
- Runtime exceptions
- Performance issues
- Security vulnerabilities

IMMEDIATELY mark as solved when fixed:
- Include exact solution steps
- Note which files were changed
- Record what approach worked
```

### Database Tool Usage
```
Before starting work: mcp__queen-mcp__get_project_context (get full context)
During development: mcp__queen-mcp__update_agent_activity (show progress)
When stuck: mcp__queen-mcp__get_similar_problems (check past solutions)
When solved: mcp__queen-mcp__store_memory (save the approach)
Task updates: mcp__queen-mcp__update_task_progress (track completion)
Feature context: mcp__queen-mcp__get_feature_context (get feature details)
Task dependencies: mcp__queen-mcp__check_task_dependencies (can I start this?)
```

### Memory Categories
- **important_pattern**: Python code templates and structures
- **key_decision**: Why we chose X over Y (framework, library, approach)
- **critical_knowledge**: Must-know Python/project rules
- **team_preference**: How this team likes to write Python
- **project_rule**: Non-negotiable project standards

## 🎪 Agent Workflow Integration

### Status Transitions
```
Building agents (pythonking/fastapi_backend/debugpy): todo → in_progress → coding_done
Backend validation (fastapi_backend): coding_done → validated OR needs_fixes (for API/database tasks)
CLI validation (pythonking): coding_done → validated OR needs_fixes (for CLI/general tasks)
Debug agent (debugpy): needs_fixes → coding_done (loop back)
Final: validated → complete
```

### Validation Agent Selection
- **API/Backend tasks** (FastAPI, database, auth) → Use `fastapi_backend`
- **CLI/General tasks** (command-line, utilities, general Python) → Use `pythonking`
- **Error resolution** (debugging, test failures, issues) → Use `debugpy`
- **Full-stack features** → Use appropriate agents for respective parts

### Memory-First Development
- Check Queen memory before building anything new
- Store successful Python approaches immediately
- Update agent status frequently for dashboard visibility
- Report problems immediately for team learning

## 🐍 Python-Specific Best Practices

### Modern Python Features
```python
# Type hints with modern syntax (Python 3.10+)
def process_items(items: list[str]) -> dict[str, int]:
    return {item: len(item) for item in items}

# Async/await patterns
async def fetch_user_data(user_id: int) -> Optional[User]:
    async with httpx.AsyncClient() as client:
        response = await client.get(f"/users/{user_id}")
        return User.parse_obj(response.json()) if response.status_code == 200 else None

# Context managers for resource handling
async def process_with_database():
    async with get_db_session() as session:
        # Database operations
        await session.commit()
```

### Error Handling Patterns
```python
# Specific exception handling
try:
    result = await risky_operation()
except ValueError as e:
    logger.error(f"Invalid input: {e}")
    raise HTTPException(status_code=400, detail=str(e))
except DatabaseError as e:
    logger.error(f"Database error: {e}")
    raise HTTPException(status_code=500, detail="Internal server error")

# Custom exceptions
class UserNotFoundError(Exception):
    """Raised when a user is not found in the database."""
    pass
```

### FastAPI Patterns
```python
# Dependency injection
from fastapi import Depends

async def get_current_user(token: str = Depends(get_auth_token)) -> User:
    # Authentication logic
    return user

@app.post("/api/users", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> UserResponse:
    # Endpoint implementation
    pass
```

## 🧪 Testing Strategy

### Test Organization
```
tests/
├── __init__.py
├── conftest.py              # Shared fixtures
├── unit/
│   ├── test_models.py       # Model tests
│   └── test_services.py     # Service tests
├── integration/
│   ├── test_api.py          # API endpoint tests
│   └── test_database.py     # Database tests
└── fixtures/
    └── sample_data.py       # Test data
```

### Async Testing
```python
@pytest.mark.asyncio
async def test_async_database_operation():
    async with get_test_db_session() as session:
        user = User(email="test@example.com", name="Test User")
        session.add(user)
        await session.commit()

        result = await session.get(User, user.id)
        assert result.email == "test@example.com"
```

**Philosophy**: Build clean, working Python code while continuously feeding the Queen database with knowledge that helps future LLMs work more effectively with modern Python development practices.