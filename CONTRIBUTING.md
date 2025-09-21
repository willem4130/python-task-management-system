# 🤝 Contributing to Task Management System

Thank you for your interest in contributing to the Task Management System! This document provides guidelines and information for contributors.

## 🎯 Code of Conduct

This project follows a simple code of conduct:
- Be respectful and inclusive
- Focus on constructive feedback
- Help maintain a welcoming environment
- Report inappropriate behavior to the maintainers

## 🚀 Getting Started

### Prerequisites
- Python 3.12 or higher
- [uv](https://github.com/astral-sh/uv) package manager (recommended)
- Git for version control
- Basic familiarity with async Python and CLI development

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/task-management-system.git
   cd task-management-system
   ```

2. **Install Dependencies**
   ```bash
   # With uv (recommended)
   uv sync --dev

   # Or with pip
   pip install -r requirements-dev.txt
   ```

3. **Setup Pre-commit Hooks**
   ```bash
   uv run pre-commit install
   ```

4. **Verify Installation**
   ```bash
   # Run tests to ensure everything works
   uv run pytest

   # Check code quality
   uv run ruff check .
   uv run mypy src/
   ```

## 📋 Development Workflow

### 1. Create a Feature Branch
```bash
git checkout -b feature/your-feature-name
```

### 2. Make Your Changes
- Follow the coding standards (see below)
- Write tests for new functionality
- Update documentation as needed
- Test your changes thoroughly

### 3. Run Quality Checks
```bash
# Format code
uv run ruff format .

# Check for issues
uv run ruff check .

# Type checking
uv run mypy src/

# Run tests
uv run pytest --cov=src
```

### 4. Commit Your Changes
```bash
# Use conventional commit format
git commit -m "feat: add task search by tags functionality"
git commit -m "fix: resolve timezone comparison error"
git commit -m "docs: update API documentation"
```

### 5. Push and Create PR
```bash
git push origin feature/your-feature-name
```

## 📏 Coding Standards

### Python Code Style

**We use modern Python best practices:**

- **Python 3.12+** features and syntax
- **Type hints** for all function signatures
- **Async/await** for I/O operations
- **Dataclasses/Pydantic** for data structures
- **Context managers** for resource handling

**Example of good code:**
```python
async def create_task(
    self,
    task_data: TaskCreate,
    session: AsyncSession
) -> TaskResponse:
    """Create a new task with validation."""
    # Validate input
    if not task_data.title.strip():
        raise TaskValidationError("Title cannot be empty")

    # Create task
    task = Task(
        id=str(uuid4()),
        title=task_data.title.strip(),
        created_at=datetime.now(UTC)
    )

    # Save to database
    session.add(task)
    await session.commit()

    return TaskResponse.model_validate(task)
```

### Code Formatting

**Automated with Ruff:**
```bash
# Format all code
uv run ruff format .

# Check formatting
uv run ruff check .
```

**Key Rules:**
- Line length: 88 characters
- Use double quotes for strings
- Remove unused imports
- Sort imports automatically
- No trailing whitespace

### Type Checking

**Strict MyPy configuration:**
```bash
# Check types
uv run mypy src/
```

**Requirements:**
- All public functions must have type hints
- Use `Optional[Type]` for nullable values
- Use `Union[Type1, Type2]` for multiple types
- Import types from `typing` module

### Error Handling

**Best Practices:**
```python
# Good: Specific exception types
try:
    result = await risky_operation()
except ValueError as e:
    logger.error(f"Invalid input: {e}")
    raise TaskValidationError(f"Invalid data: {e}")
except DatabaseError as e:
    logger.error(f"Database error: {e}")
    raise

# Bad: Bare except clause
try:
    result = await risky_operation()
except:  # ❌ Never do this
    pass
```

## 🧪 Testing Guidelines

### Test Structure
```
tests/
├── conftest.py              # Shared fixtures
├── unit/                    # Fast, isolated tests
│   ├── test_models.py
│   ├── test_services.py
│   └── test_repositories.py
├── integration/             # End-to-end tests
│   ├── test_cli.py
│   └── test_database.py
└── fixtures/                # Test data
    └── sample_data.py
```

### Writing Tests

**Test Naming Convention:**
```python
def test_should_create_task_with_valid_data():
    """Test names should describe expected behavior."""
    pass

def test_should_raise_error_when_title_is_empty():
    """Use 'should' to describe expected outcomes."""
    pass
```

**Async Testing:**
```python
@pytest.mark.asyncio
async def test_create_task_success():
    """Test async operations properly."""
    async with get_test_session() as session:
        service = TaskService(session)

        task_data = TaskCreate(
            title="Test Task",
            category="Testing"
        )

        result = await service.create_task(task_data)

        assert result.title == "Test Task"
        assert result.category == "Testing"
```

**Test Coverage Requirements:**
- Maintain >90% coverage for new code
- Test both success and failure paths
- Include edge cases and boundary conditions
- Mock external dependencies appropriately

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src --cov-report=term-missing

# Run specific test file
uv run pytest tests/unit/test_task_service.py

# Run tests matching pattern
uv run pytest -k "test_create_task"

# Run tests in parallel
uv run pytest -n auto
```

## 📚 Documentation

### Documentation Standards

**All public APIs must have docstrings:**
```python
async def create_task(self, task_data: TaskCreate) -> TaskResponse:
    """Create a new task with validation.

    Args:
        task_data: Task creation data including title, category, etc.

    Returns:
        TaskResponse: Created task with generated ID and timestamps.

    Raises:
        TaskValidationError: If task data is invalid.
        DatabaseError: If database operation fails.

    Example:
        >>> task_data = TaskCreate(title="Test", category="Work")
        >>> task = await service.create_task(task_data)
        >>> print(task.title)
        "Test"
    """
```

**Update README for user-facing changes:**
- Add new commands to usage examples
- Update feature lists
- Include new configuration options
- Add troubleshooting for common issues

**Architecture documentation:**
- Update ARCHITECTURE.md for significant changes
- Document new design patterns
- Explain performance considerations
- Include diagrams for complex flows

## 🐛 Bug Reports

### Before Reporting
1. Search existing issues
2. Try to reproduce the bug
3. Test with the latest version
4. Check if it's already fixed in main branch

### Bug Report Template
```markdown
## Bug Description
Brief description of the issue

## Steps to Reproduce
1. Step one
2. Step two
3. Step three

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- OS: macOS/Linux/Windows
- Python version: 3.12.x
- Package version: 1.0.0

## Additional Context
Any other relevant information
```

## ✨ Feature Requests

### Feature Request Template
```markdown
## Feature Description
Brief description of the proposed feature

## Problem Statement
What problem does this solve?

## Proposed Solution
How should this feature work?

## Alternatives Considered
Other approaches you've considered

## Additional Context
Any other relevant information
```

## 🔄 Pull Request Process

### PR Checklist
- [ ] Code follows style guidelines
- [ ] Tests pass locally
- [ ] Tests added for new functionality
- [ ] Documentation updated
- [ ] Commit messages follow convention
- [ ] PR description explains changes
- [ ] Breaking changes documented

### PR Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing performed

## Screenshots (if applicable)
Add screenshots for UI changes
```

### Review Process
1. Automated checks must pass
2. At least one maintainer review required
3. All feedback must be addressed
4. Squash and merge when approved

## 🏷️ Commit Message Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Build/tooling changes

**Examples:**
```bash
git commit -m "feat(cli): add task search by tags"
git commit -m "fix(db): resolve timezone comparison error"
git commit -m "docs: update installation instructions"
git commit -m "test: add integration tests for export"
```

## 🏗️ Architecture Guidelines

### Adding New Features

**Follow the layered architecture:**
1. **CLI Layer**: Add commands in `commands/`
2. **Service Layer**: Add business logic in `services/`
3. **Repository Layer**: Add data access in `repositories/`
4. **Model Layer**: Add schemas in `models/schemas/`

**Example: Adding a new command**
```python
# 1. Add CLI command (commands/tasks.py)
@app.command("archive")
def archive_task(task_id: str):
    """Archive a completed task."""
    # CLI logic here

# 2. Add service method (services/task_service.py)
async def archive_task(self, task_id: str) -> bool:
    """Archive a task."""
    # Business logic here

# 3. Add repository method (repositories/task_repository.py)
async def archive_task(self, task_id: str) -> bool:
    """Update task archive status."""
    # Data access here
```

### Performance Considerations

**Database Operations:**
- Use async operations for all database calls
- Implement proper indexing for queries
- Use bulk operations for multiple items
- Consider pagination for large result sets

**Memory Management:**
- Use context managers for resources
- Avoid loading large datasets into memory
- Implement proper cleanup in error cases
- Monitor memory usage in tests

### Security Guidelines

**Input Validation:**
- Validate all user inputs with Pydantic
- Sanitize data before database operations
- Use parameterized queries
- Implement rate limiting where appropriate

**Error Handling:**
- Don't expose sensitive information in errors
- Log security events appropriately
- Use secure defaults for all configurations
- Validate file paths and operations

## 🚀 Release Process

### Version Numbering
We follow [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist
- [ ] All tests pass
- [ ] Performance benchmarks meet requirements
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Version bumped in pyproject.toml
- [ ] Git tag created
- [ ] Release notes written

## 📞 Getting Help

### Where to Ask Questions
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and ideas
- **Code Review**: Pull request discussions

### Response Times
- **Bug reports**: Within 48 hours
- **Feature requests**: Within 1 week
- **Pull requests**: Within 3 days

### Maintainer Contact
For sensitive issues or private discussions, contact the maintainers directly.

---

**Thank you for contributing to the Task Management System! 🎯**

Your contributions help make this tool better for everyone. Whether it's reporting bugs, suggesting features, or submitting code, every contribution is valued and appreciated.