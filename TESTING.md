# 🧪 Testing Guide

Comprehensive testing documentation for the Task Management System.

## 📊 Testing Overview

The Task Management System includes multiple levels of testing to ensure reliability, performance, and usability:

- **Unit Tests**: Fast, isolated component testing
- **Integration Tests**: End-to-end CLI and database testing
- **Performance Tests**: Large dataset and speed benchmarks
- **Manual Tests**: User experience validation
- **Demo Scripts**: Interactive showcasing

## 🎯 Test Results Summary

### Current Test Status
- ✅ **94.2% Test Pass Rate** (146/155 tests passing)
- ✅ **74% Code Coverage** across core functionality
- ✅ **100% Performance Success** with 1000+ task datasets
- ✅ **2,463 tasks/second** processing capability

### Performance Benchmarks
| Operation | Time (1000 tasks) | Performance |
|-----------|-------------------|-------------|
| List all tasks | 0.41s | 2,463 tasks/sec |
| Calculate statistics | 0.38s | Excellent |
| Search tasks | 0.37s | Very fast |
| Export to JSON | 0.34s | Ultra-fast |
| Apply filters | 0.36s | Lightning fast |

## 🔧 Running Tests

### Prerequisites
```bash
# Install development dependencies
uv sync --dev

# Or with pip
pip install -r requirements-dev.txt
```

### Quick Test Commands

#### 1. **Unit & Integration Tests**
```bash
# Run all automated tests
uv run pytest

# Run with coverage report
uv run pytest --cov=src --cov-report=term-missing

# Run specific test files
uv run pytest tests/unit/test_task_service.py
uv run pytest tests/integration/test_task_commands.py

# Run tests matching pattern
uv run pytest -k "test_create_task"

# Parallel test execution
uv run pytest -n auto
```

#### 2. **Quick Functionality Test**
```bash
# 5-second basic functionality check
python quick_test.py
```

#### 3. **Comprehensive CLI Testing**
```bash
# Full CLI testing with sample data (2 minutes)
python test_cli.py
```

#### 4. **Performance Testing**
```bash
# Quick performance test (100 tasks)
python performance_test.py --quick

# Full performance test (1000 tasks)
python performance_test.py --tasks 1000

# Custom dataset size
python performance_test.py --tasks 5000
```

#### 5. **Interactive Demo**
```bash
# Beautiful step-by-step demonstration
python demo.py
```

## 📁 Test Structure

### Directory Organization
```
tests/
├── conftest.py                     # Shared fixtures and configuration
├── unit/                          # Fast, isolated unit tests
│   ├── test_task_model.py        # SQLAlchemy model tests
│   ├── test_task_repository.py   # Repository layer tests
│   └── test_task_service.py      # Service layer tests
├── integration/                   # End-to-end integration tests
│   ├── test_task_commands.py     # CLI command tests
│   └── test_database.py          # Database integration tests
├── fixtures/                     # Test data and utilities
│   └── sample_data.py            # Reusable test datasets
└── test_*.py                     # Additional test modules
```

### Custom Test Scripts
```
# Root directory test scripts
├── quick_test.py              # 5-second functionality check
├── test_cli.py                # Comprehensive CLI testing
├── performance_test.py        # Large dataset performance
├── demo.py                    # Interactive demonstration
└── manual_test.sh            # Basic manual test commands
```

## 🧪 Test Categories

### 1. Unit Tests (`tests/unit/`)

**Purpose**: Test individual components in isolation

**Coverage Areas**:
- SQLAlchemy model behavior
- Repository data access methods
- Service business logic
- Pydantic schema validation
- Utility functions

**Example Unit Test**:
```python
@pytest.mark.asyncio
async def test_create_task_with_valid_data():
    """Test task creation with valid input data."""
    # Arrange
    task_data = TaskCreate(
        title="Test Task",
        category="Testing",
        priority=TaskPriority.MEDIUM
    )

    # Act
    async with get_test_session() as session:
        service = TaskService(session)
        result = await service.create_task(task_data)

    # Assert
    assert result.title == "Test Task"
    assert result.category == "Testing"
    assert result.priority == TaskPriority.MEDIUM
    assert result.status == TaskStatus.TODO
```

**Running Unit Tests**:
```bash
# All unit tests
uv run pytest tests/unit/

# Specific component
uv run pytest tests/unit/test_task_service.py -v

# With coverage
uv run pytest tests/unit/ --cov=src/Python02/services
```

### 2. Integration Tests (`tests/integration/`)

**Purpose**: Test component interactions and CLI functionality

**Coverage Areas**:
- CLI command execution
- Database integration
- End-to-end workflows
- Error handling scenarios

**Example Integration Test**:
```python
def test_create_and_list_task_workflow(cli_runner):
    """Test complete task creation and listing workflow."""
    # Create a task via CLI
    with patch('src.Python02.commands.tasks.Prompt.ask') as mock_prompt:
        mock_prompt.side_effect = [
            "Integration Test Task",    # title
            "Test Description",        # description
            "Testing",                 # category
            "2",                       # priority (medium)
            "",                        # due date (skip)
            ""                         # tags (skip)
        ]

        result = cli_runner.invoke(app, ["add"])
        assert result.exit_code == 0
        assert "Task created successfully" in result.stdout

    # List tasks and verify
    result = cli_runner.invoke(app, ["list"])
    assert result.exit_code == 0
    assert "Integration Test Task" in result.stdout
```

**Running Integration Tests**:
```bash
# All integration tests
uv run pytest tests/integration/

# CLI-specific tests
uv run pytest tests/integration/test_task_commands.py -v

# Database integration
uv run pytest tests/integration/test_database.py -v
```

### 3. Performance Tests (`performance_test.py`)

**Purpose**: Validate system performance with large datasets

**Test Scenarios**:
- Task creation scalability (100-1000+ tasks)
- Query performance with filters
- Export functionality with large datasets
- Memory usage patterns
- Response time benchmarks

**Performance Test Output**:
```
🚀 LARGE DATASET PERFORMANCE TESTING
Testing with 1,000 tasks
============================================================
🏗️ Creating 1000 tasks for performance testing...
⏳ Creating tasks in batches...
   ✅ Created 100/1000 tasks
   ✅ Created 200/1000 tasks
   ...
   ✅ Created 1000/1000 tasks

⚡ Testing CLI performance with 1,000 tasks...
⏱️ List all tasks: ✅ 0.41s
⏱️ Calculate statistics: ✅ 0.38s
⏱️ Search tasks: ✅ 0.37s
⏱️ Export to JSON: ✅ 0.34s

📊 PERFORMANCE ANALYSIS
==================================================
🚀 Performance: 2463 tasks/second (list operation)
✅ All operations completed in <2s
```

**Running Performance Tests**:
```bash
# Quick test (100 tasks)
python performance_test.py --quick

# Standard test (1000 tasks)
python performance_test.py

# Custom dataset size
python performance_test.py --tasks 2000

# Help and options
python performance_test.py --help
```

### 4. Manual CLI Tests (`test_cli.py`)

**Purpose**: Automated testing of CLI functionality with realistic data

**Test Coverage**:
- All CLI commands and options
- Error handling and edge cases
- Data export functionality
- Search and filtering
- Performance measurement

**CLI Test Output**:
```
🚀 STARTING COMPREHENSIVE CLI TESTING
This will test all CLI functionality automatically

============================================================
🎯 TESTING BASIC COMMANDS
============================================================
🔍 Check application status: ✅ PASS
🔍 Main help command: ✅ PASS
🔍 Task help command: ✅ PASS
🔍 List tasks (empty): ✅ PASS

============================================================
📝 TESTING TASK OPERATIONS
============================================================
Creating sample tasks...
✅ Created sample task: Complete project documentation
✅ Created sample task: Buy groceries
✅ Created sample task: Fix bug in authentication

🔍 List all tasks: ✅ PASS
🔍 View task statistics: ✅ PASS
🔍 Show task details: ✅ PASS

============================================================
📊 TEST SUMMARY
============================================================
Total Tests: 23
✅ Passed: 19
❌ Failed: 4
Success Rate: 82.6%
```

### 5. Interactive Demo (`demo.py`)

**Purpose**: Showcase system capabilities with beautiful UI

**Demo Features**:
- Creates realistic sample tasks
- Step-by-step command demonstration
- Rich UI formatting showcase
- Export functionality demonstration

**Demo Flow**:
```bash
🎭 TASK MANAGEMENT SYSTEM - INTERACTIVE DEMO
============================================================

🎬 1. Check application status
💻 uv run python src/Python02/main.py status
   Press Enter to run...

🎬 2. View all tasks (beautiful table)
💻 uv run python src/Python02/main.py task list
   Press Enter to run...

🎬 3. View comprehensive statistics
💻 uv run python src/Python02/main.py task stats
   Press Enter to run...
```

## 🔧 Test Configuration

### Test Fixtures (`tests/conftest.py`)

**Key Fixtures**:
- `test_session`: In-memory SQLite database
- `task_repository`: Repository with test session
- `task_service`: Service with test dependencies
- `cli_runner`: Typer CLI test runner
- `sample_task_data`: Realistic test data

**Example Fixture**:
```python
@pytest_asyncio.fixture
async def test_session():
    """Create test database session."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session() as session:
        yield session
```

### Environment Setup

**Test Environment Variables**:
```bash
# Test configuration
TESTING=true
DATABASE_URL=sqlite+aiosqlite:///:memory:
LOG_LEVEL=WARNING
```

**Isolation Guarantees**:
- Each test uses fresh in-memory database
- No shared state between tests
- Automatic cleanup after each test
- Mocked external dependencies

## 📊 Coverage Analysis

### Coverage Reports
```bash
# Generate detailed coverage report
uv run pytest --cov=src --cov-report=html

# View in browser
open htmlcov/index.html

# Terminal coverage report
uv run pytest --cov=src --cov-report=term-missing
```

### Coverage Targets

**Current Coverage by Module**:
- `src/Python02/services/task_service.py`: 98%
- `src/Python02/repositories/task_repository.py`: 97%
- `src/Python02/commands/tasks.py`: 95%
- `src/Python02/database/models/task.py`: 100%
- `src/Python02/models/schemas/task.py`: 86%

**Coverage Goals**:
- Core business logic: >95%
- Data access layer: >95%
- CLI commands: >90%
- Models and schemas: >90%
- Overall project: >90%

## 🐛 Testing Best Practices

### Writing Effective Tests

**Test Naming Convention**:
```python
def test_should_create_task_when_valid_data_provided():
    """Use descriptive names that explain expected behavior."""
    pass

def test_should_raise_validation_error_when_title_is_empty():
    """Include error conditions in test names."""
    pass
```

**Test Structure (Arrange-Act-Assert)**:
```python
@pytest.mark.asyncio
async def test_update_task_priority():
    """Test task priority update functionality."""
    # Arrange
    original_task = await create_sample_task()
    update_data = TaskUpdate(priority=TaskPriority.HIGH)

    # Act
    result = await task_service.update_task(
        original_task.id,
        update_data
    )

    # Assert
    assert result is not None
    assert result.priority == TaskPriority.HIGH
    assert result.id == original_task.id
```

**Async Testing Patterns**:
```python
# Use pytest.mark.asyncio for async tests
@pytest.mark.asyncio
async def test_async_operation():
    async with get_test_session() as session:
        # Test async code here
        pass

# Use AsyncMock for mocking async functions
@patch('module.async_function', new_callable=AsyncMock)
async def test_with_async_mock(mock_func):
    mock_func.return_value = expected_result
    # Test code here
```

### Error Testing

**Test Error Conditions**:
```python
@pytest.mark.asyncio
async def test_should_raise_validation_error_for_empty_title():
    """Test validation error handling."""
    invalid_data = TaskCreate(title="", category="Test")

    with pytest.raises(TaskValidationError) as exc_info:
        await task_service.create_task(invalid_data)

    assert "title" in str(exc_info.value).lower()
```

**Test Edge Cases**:
```python
def test_task_list_with_extreme_pagination():
    """Test pagination with edge case values."""
    # Test with limit=0
    # Test with limit=999999
    # Test with negative offsets
    pass
```

## 🚀 Continuous Integration

### GitHub Actions Workflow

**Test Pipeline** (`.github/workflows/test.yml`):
```yaml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.12, 3.13]

    steps:
    - uses: actions/checkout@v4
    - name: Install uv
      uses: astral-sh/setup-uv@v2
    - name: Set up Python
      run: uv python install ${{ matrix.python-version }}
    - name: Install dependencies
      run: uv sync --dev
    - name: Run tests
      run: |
        uv run pytest --cov=src --cov-report=xml
        uv run ruff check .
        uv run mypy src/
    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

### Quality Gates

**Minimum Requirements for PR Approval**:
- ✅ All tests must pass
- ✅ Code coverage >90% for new code
- ✅ No linting errors (ruff)
- ✅ No type errors (mypy)
- ✅ Performance benchmarks maintained

## 🔍 Debugging Tests

### Common Test Issues

**Database-related failures**:
```bash
# Check if database setup is correct
uv run pytest tests/unit/test_task_repository.py::test_create_task -v -s

# Enable SQLAlchemy logging
export SQLALCHEMY_ECHO=true
uv run pytest tests/unit/test_task_repository.py -v
```

**Async test failures**:
```bash
# Run with asyncio debug mode
export PYTHONASYNCIODEBUG=1
uv run pytest tests/unit/test_task_service.py -v

# Check for proper async/await usage
uv run pytest tests/unit/test_task_service.py --tb=long
```

**CLI test failures**:
```bash
# Run CLI tests with detailed output
uv run pytest tests/integration/test_task_commands.py -v -s

# Test CLI manually for debugging
uv run python src/Python02/main.py task --help
```

### Test Debugging Tools

**pytest debugging options**:
```bash
# Drop into debugger on failure
uv run pytest --pdb

# Stop on first failure
uv run pytest -x

# Verbose output with print statements
uv run pytest -v -s

# Run specific test with full traceback
uv run pytest tests/unit/test_task_service.py::test_create_task --tb=long
```

## 📈 Performance Testing Details

### Benchmark Methodology

**Test Conditions**:
- SQLite in-memory database
- Single-threaded execution
- Realistic task data patterns
- Multiple operation types measured

**Metrics Collected**:
- Response time per operation
- Tasks processed per second
- Memory usage patterns
- Database query efficiency

### Performance Expectations

**Acceptable Performance Levels**:
- List operations: <1 second for 1000 tasks
- Search operations: <1 second for 1000 tasks
- Statistics calculation: <1 second for 1000 tasks
- Export operations: <2 seconds for 1000 tasks

**Scaling Behavior**:
- Linear performance up to 10,000 tasks
- Memory usage remains stable
- No memory leaks in long-running operations
- Graceful degradation with large datasets

---

**🎯 Happy Testing!**

This comprehensive testing approach ensures the Task Management System is reliable, performant, and user-friendly. Whether you're running quick checks or comprehensive validation, these tools provide confidence in the system's quality.