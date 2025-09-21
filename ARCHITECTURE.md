# 🏗️ Architecture Documentation

## Overview

The Task Management System follows a clean architecture pattern with clear separation of concerns, leveraging modern Python async patterns and best practices.

## 🔄 Architecture Principles

### 1. **Layered Architecture**
```
┌─────────────────────────────────────┐
│             CLI Layer               │  ← Typer + Rich UI
├─────────────────────────────────────┤
│           Service Layer             │  ← Business Logic
├─────────────────────────────────────┤
│         Repository Layer            │  ← Data Access
├─────────────────────────────────────┤
│           Model Layer               │  ← SQLAlchemy + Pydantic
├─────────────────────────────────────┤
│          Database Layer             │  ← SQLite with Migrations
└─────────────────────────────────────┘
```

### 2. **Async-First Design**
- All database operations are async
- Non-blocking I/O for better performance
- Proper session management with context managers
- Graceful error handling throughout the async chain

### 3. **Type Safety**
- Comprehensive type hints with mypy strict mode
- Pydantic models for data validation
- SQLAlchemy typed models
- Type-safe configuration management

## 📁 Project Structure

```
src/Python02/
├── main.py                          # Application entry point
├── commands/                        # CLI command modules
│   ├── __init__.py
│   ├── tasks.py                    # Task management commands
│   ├── config.py                   # Configuration commands
│   ├── data.py                     # Data management commands
│   └── example.py                  # Example/demo commands
├── core/                           # Core application logic
│   ├── __init__.py
│   ├── config.py                   # Configuration management
│   └── logging.py                  # Logging configuration
├── database/                       # Database layer
│   ├── __init__.py
│   ├── base.py                     # Database base configuration
│   ├── session.py                  # Session management
│   ├── models/                     # SQLAlchemy models
│   │   ├── __init__.py
│   │   └── task.py                # Task model and enums
│   └── migrations/                 # Alembic migrations
│       ├── __init__.py
│       ├── env.py                 # Migration environment
│       └── versions/              # Migration files
├── models/                         # Data models
│   ├── __init__.py
│   └── schemas/                   # Pydantic schemas
│       ├── __init__.py
│       └── task.py               # Task schemas
├── repositories/                   # Data access layer
│   ├── __init__.py
│   ├── base.py                    # Base repository patterns
│   └── task_repository.py        # Task data access
├── services/                       # Business logic layer
│   ├── __init__.py
│   └── task_service.py           # Task business logic
└── utils/                          # Utility functions
    └── __init__.py
```

## 🔧 Component Details

### CLI Layer (`commands/`)

**Responsibilities:**
- User interface and interaction
- Command parsing and validation
- Rich UI formatting and display
- Error presentation

**Key Technologies:**
- **Typer**: Command-line interface framework
- **Rich**: Terminal formatting and tables
- **Click**: Underlying CLI framework (via Typer)

**Design Patterns:**
- Command pattern for CLI operations
- Dependency injection for service access
- Async context managers for database sessions

### Service Layer (`services/`)

**Responsibilities:**
- Business logic and complex operations
- Data validation and transformation
- Cross-cutting concerns (statistics, exports)
- Transaction management

**Key Features:**
- `TaskService` handles all task business logic
- `TaskValidationError` for business rule violations
- `TaskStatistics` data model for analytics
- Bulk operations for performance

**Example:**
```python
class TaskService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = TaskRepository(session)

    async def create_task(self, task_data: TaskCreate) -> TaskResponse:
        self.validate_task_data(task_data)
        task = await self.repository.create_task(task_data)
        await self.session.commit()
        return TaskResponse.model_validate(task)
```

### Repository Layer (`repositories/`)

**Responsibilities:**
- Data access and persistence
- Query optimization
- Database-specific operations
- Raw data transformation

**Key Features:**
- `TaskRepository` provides data access methods
- Generic `BaseRepository` for common operations
- Async query execution
- Proper error handling and logging

**Example:**
```python
class TaskRepository:
    async def create_task(self, task_data: TaskCreate) -> Task:
        task = Task(
            id=str(uuid4()),
            title=task_data.title,
            description=task_data.description,
            # ... other fields
        )
        self.session.add(task)
        await self.session.flush()
        return task
```

### Model Layer (`models/` and `database/models/`)

**Two Types of Models:**

1. **SQLAlchemy Models** (`database/models/`):
   - Database schema definition
   - Relationships and constraints
   - Database-specific types

2. **Pydantic Schemas** (`models/schemas/`):
   - API input/output validation
   - Serialization/deserialization
   - Type conversion and validation

**Example Models:**
```python
# SQLAlchemy Model
class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    priority: Mapped[TaskPriority] = mapped_column(Enum(TaskPriority))

# Pydantic Schema
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
```

### Database Layer (`database/`)

**Components:**
- **Session Management**: Async session factory and context managers
- **Migrations**: Alembic-based schema versioning
- **Connection Handling**: SQLite with proper async support

**Session Management:**
```python
class DatabaseManager:
    async def get_session(self) -> AsyncSession:
        async with self.async_session_maker() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
```

## 🔄 Data Flow

### Task Creation Flow
```
1. CLI Command (task add)
   ↓
2. User Input Collection (Typer prompts)
   ↓
3. TaskCreate Schema Validation (Pydantic)
   ↓
4. TaskService.create_task() (Business Logic)
   ↓
5. TaskRepository.create_task() (Data Access)
   ↓
6. SQLAlchemy Task Model (Database)
   ↓
7. Session Commit & Response (TaskResponse)
   ↓
8. Rich UI Display (Success Message)
```

### Task Listing Flow
```
1. CLI Command (task list --status todo)
   ↓
2. Filter Parameter Parsing (Typer)
   ↓
3. TaskService.get_tasks_by_status() (Business Logic)
   ↓
4. TaskRepository.get_tasks_by_status() (Query Builder)
   ↓
5. SQLAlchemy Query Execution (Database)
   ↓
6. TaskResponse Schema Conversion (Pydantic)
   ↓
7. Rich Table Formatting (UI Display)
```

## ⚡ Performance Optimizations

### Database Optimizations
- **Proper Indexing**: Primary keys and frequently queried fields
- **Async Operations**: Non-blocking database calls
- **Connection Pooling**: Efficient connection management
- **Bulk Operations**: Batch processing for multiple operations

### Query Optimizations
- **Selective Loading**: Only load required fields
- **Pagination**: Limit large result sets
- **Query Planning**: Optimized WHERE clauses
- **Lazy Loading**: Load related data only when needed

### Memory Management
- **Context Managers**: Automatic resource cleanup
- **Session Scoping**: Proper session lifecycle
- **Object Lifecycle**: Clear object references
- **Garbage Collection**: Efficient memory usage

## 🛡️ Error Handling Strategy

### Error Categories
1. **Validation Errors**: Invalid input data
2. **Business Logic Errors**: Rule violations
3. **Database Errors**: Connection or query issues
4. **System Errors**: Infrastructure problems

### Error Flow
```
Exception Occurs
   ↓
Service Layer Catches & Logs
   ↓
Converts to User-Friendly Message
   ↓
CLI Layer Displays with Rich Formatting
   ↓
Graceful Exit with Appropriate Code
```

### Example Error Handling
```python
try:
    task = await service.create_task(task_data)
except TaskValidationError as e:
    console.print(f"[red]❌ {e}[/red]")
    raise typer.Exit(1)
except DatabaseError as e:
    console.print("[red]❌ Database error occurred[/red]")
    logger.error(f"Database error: {e}")
    raise typer.Exit(1)
```

## 🧪 Testing Architecture

### Test Structure
```
tests/
├── conftest.py                     # Shared fixtures
├── unit/                          # Unit tests
│   ├── test_task_model.py        # Model testing
│   ├── test_task_repository.py   # Repository testing
│   └── test_task_service.py      # Service testing
├── integration/                   # Integration tests
│   ├── test_task_commands.py     # CLI testing
│   └── test_database.py          # Database testing
└── fixtures/                     # Test data
```

### Testing Patterns
- **Async Testing**: pytest-asyncio for async test support
- **Database Testing**: In-memory SQLite for isolation
- **Mock Objects**: AsyncMock for service dependencies
- **Fixture Management**: Reusable test data and setups

## 🔮 Future Architecture Considerations

### Scalability Improvements
- **Database Migrations**: PostgreSQL for production
- **Caching Layer**: Redis for frequently accessed data
- **API Layer**: FastAPI REST API for web interface
- **Message Queues**: Background job processing

### Extensibility Points
- **Plugin System**: Custom command extensions
- **Configuration Providers**: Multiple config sources
- **Storage Backends**: Alternative database support
- **UI Themes**: Customizable Rich styling

### Security Enhancements
- **Authentication**: User management system
- **Authorization**: Role-based access control
- **Encryption**: Sensitive data protection
- **Audit Logging**: Change tracking and history

## 📚 References

- [SQLAlchemy Async Documentation](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Typer Documentation](https://typer.tiangolo.com/)
- [Rich Documentation](https://rich.readthedocs.io/)
- [Clean Architecture Principles](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)