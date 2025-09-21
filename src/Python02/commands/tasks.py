"""Task management CLI commands with Rich display and interactive features."""

from datetime import datetime, UTC
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm
from rich.columns import Columns
from rich import box

from ..database.session import db_manager
from ..database.models.task import TaskPriority, TaskStatus
from ..models.schemas.task import TaskCreate, TaskUpdate
from ..services.task_service import TaskService, TaskValidationError

console = Console()
app = typer.Typer(name="task", help="Task management commands")


# Color mappings for consistent styling
PRIORITY_COLORS = {
    TaskPriority.LOW: "dim blue",
    TaskPriority.MEDIUM: "yellow",
    TaskPriority.HIGH: "orange3",
    TaskPriority.URGENT: "red",
}

STATUS_COLORS = {
    TaskStatus.TODO: "blue",
    TaskStatus.IN_PROGRESS: "yellow",
    TaskStatus.DONE: "green",
    TaskStatus.CANCELLED: "red",
}

STATUS_ICONS = {
    TaskStatus.TODO: "⭕",
    TaskStatus.IN_PROGRESS: "🔄",
    TaskStatus.DONE: "✅",
    TaskStatus.CANCELLED: "❌",
}

PRIORITY_ICONS = {
    TaskPriority.LOW: "🔵",
    TaskPriority.MEDIUM: "🟡",
    TaskPriority.HIGH: "🟠",
    TaskPriority.URGENT: "🔴",
}


async def get_task_service():
    """Get task service with database session."""
    async for session in db_manager.get_session():
        yield TaskService(session)


async def run_with_service(func):
    """Helper to properly run async function with service cleanup."""
    async for service in get_task_service():
        result = await func(service)
        # Ensure all pending operations are awaited before returning
        await service.session.commit()
        await service.session.close()
        return result


def format_datetime(dt: Optional[datetime]) -> str:
    """Format datetime for display."""
    if not dt:
        return "-"
    return dt.strftime("%Y-%m-%d %H:%M")


def format_date(dt: Optional[datetime]) -> str:
    """Format date for display."""
    if not dt:
        return "-"
    return dt.strftime("%Y-%m-%d")


def get_overdue_style(due_date: Optional[datetime], status: TaskStatus) -> str:
    """Get style for overdue tasks."""
    if not due_date or status in (TaskStatus.DONE, TaskStatus.CANCELLED):
        return ""

    now = datetime.now(UTC)
    # Handle timezone-aware comparison
    if due_date.tzinfo is None:
        due_date = due_date.replace(tzinfo=UTC)

    if due_date < now:
        return "bold red"
    elif (due_date - now).days <= 1:
        return "bold yellow"
    return ""


@app.command("add")
def add_task():
    """Add a new task interactively."""
    console.print("\n[bold blue]Create New Task[/bold blue]", style="bold")
    console.print("=" * 50)

    try:
        # Collect task information interactively
        title = Prompt.ask("[bold]Task title[/bold]", console=console)
        description = Prompt.ask(
            "[dim]Description (optional)[/dim]", default="", console=console
        )

        # For now, use a placeholder werkgroep_id - in a real implementation,
        # this would be selected from available werkgroepen
        werkgroep_id = Prompt.ask(
            "[bold]Werkgroep ID[/bold] (UUID of the werkgroep this task belongs to)",
            console=console,
        )

        category = Prompt.ask("[bold]Category[/bold]", console=console)

        # Priority selection
        console.print("\n[bold]Priority levels:[/bold]")
        for i, priority in enumerate(TaskPriority, 1):
            icon = PRIORITY_ICONS[priority]
            color = PRIORITY_COLORS[priority]
            console.print(
                f"  {i}. {icon} [{color}]{(priority if isinstance(priority, str) else priority.value).title()}[/{color}]"
            )

        priority_choice = Prompt.ask(
            "Select priority (1-4)",
            choices=["1", "2", "3", "4"],
            default="2",
            console=console,
        )
        priority = list(TaskPriority)[int(priority_choice) - 1]

        # Tags
        tags_input = Prompt.ask(
            "[dim]Tags (comma-separated, optional)[/dim]", default="", console=console
        )
        tags = (
            [tag.strip() for tag in tags_input.split(",") if tag.strip()]
            if tags_input
            else []
        )

        # Due date
        due_date_input = Prompt.ask(
            "[dim]Due date (YYYY-MM-DD HH:MM or YYYY-MM-DD, optional)[/dim]",
            default="",
            console=console,
        )
        due_date = None
        if due_date_input:
            try:
                if " " in due_date_input:
                    due_date = datetime.strptime(due_date_input, "%Y-%m-%d %H:%M")
                else:
                    due_date = datetime.strptime(due_date_input, "%Y-%m-%d")
            except ValueError:
                console.print(
                    "[red]Invalid date format. Task created without due date.[/red]"
                )

        # Milestone
        is_milestone = Confirm.ask(
            "[bold]Is this a milestone task?[/bold]", default=False, console=console
        )

        # Create task
        task_data = TaskCreate(
            werkgroep_id=werkgroep_id,
            title=title,
            description=description if description else None,
            category_id=category,
            tags=tags,
            priority=priority,
            due_date=due_date,
            is_milestone=is_milestone,
        )

        # Save to database
        async def create_task_func(service):
            return await service.create_task(task_data)

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task("Creating task...", total=None)

            import asyncio

            task = asyncio.run(run_with_service(create_task_func))

        # Success message
        console.print("\n[green]✅ Task created successfully![/green]")
        console.print(f"[dim]Task ID: {task.id}[/dim]")

    except TaskValidationError as e:
        console.print(f"[red]❌ Validation Error: {e}[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]❌ Error creating task: {e}[/red]")
        raise typer.Exit(1)


@app.command("list")
def list_tasks(
    status: Optional[str] = typer.Option(
        None, "--status", "-s", help="Filter by status"
    ),
    category: Optional[str] = typer.Option(
        None, "--category", "-c", help="Filter by category"
    ),
    priority: Optional[str] = typer.Option(
        None, "--priority", "-p", help="Filter by priority"
    ),
    overdue: bool = typer.Option(False, "--overdue", help="Show only overdue tasks"),
    limit: int = typer.Option(
        50, "--limit", "-l", help="Maximum number of tasks to show"
    ),
):
    """List tasks with optional filters."""

    async def fetch_tasks_func(service):
        # Parse filter values
        status_filter = None
        if status:
            try:
                status_filter = TaskStatus(status.lower())
            except ValueError:
                console.print(f"[red]Invalid status: {status}[/red]")
                return []

        priority_filter = None
        if priority:
            try:
                priority_filter = TaskPriority(priority.lower())
            except ValueError:
                console.print(f"[red]Invalid priority: {priority}[/red]")
                return []

        if overdue:
            return await service.get_overdue_tasks()
        else:
            # Use the repository method directly through the service
            tasks = await service.repository.list_tasks(
                status=status_filter,
                category=category,
                priority=priority_filter,
                limit=limit,
            )
            from ..models.schemas.task import TaskSummary

            return [TaskSummary.model_validate(task) for task in tasks]

    import asyncio

    tasks = asyncio.run(run_with_service(fetch_tasks_func))

    if not tasks:
        console.print("[yellow]No tasks found matching the criteria.[/yellow]")
        return

    # Create table
    table = Table(
        title=f"Tasks ({len(tasks)} found)",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
    )

    table.add_column("ID", style="dim", width=8)
    table.add_column("Title", min_width=20)
    table.add_column("Category", style="cyan")
    table.add_column("Priority", justify="center", width=10)
    table.add_column("Status", justify="center", width=12)
    table.add_column("Milestone", justify="center", width=9)
    table.add_column("Due Date", justify="center", width=12)
    table.add_column("Created", style="dim", width=12)

    for task in tasks:
        # Format priority with icon and color
        priority_icon = PRIORITY_ICONS[task.priority]
        priority_color = PRIORITY_COLORS[task.priority]
        priority_text = f"{priority_icon} [{priority_color}]{(task.priority if isinstance(task.priority, str) else task.priority.value).title()}[/{priority_color}]"

        # Format status with icon and color
        status_icon = STATUS_ICONS[task.status]
        status_color = STATUS_COLORS[task.status]
        status_text = f"{status_icon} [{status_color}]{(task.status if isinstance(task.status, str) else task.status.value).replace('_', ' ').title()}[/{status_color}]"

        # Apply overdue styling
        overdue_style = get_overdue_style(task.due_date, task.status)
        title_style = overdue_style if overdue_style else ""

        # Format milestone indicator
        milestone_text = "🏁" if task.is_milestone else "-"

        table.add_row(
            task.id[:8],
            f"[{title_style}]{task.title}[/{title_style}]"
            if title_style
            else task.title,
            task.category,
            priority_text,
            status_text,
            milestone_text,
            format_date(task.due_date),
            format_date(task.created_at),
        )

    console.print(table)


@app.command("show")
def show_task(task_id: str = typer.Argument(..., help="Task ID to display")):
    """Show detailed task information."""

    async def fetch_task_func(service):
        return await service.get_task(task_id)

    import asyncio

    task = asyncio.run(run_with_service(fetch_task_func))

    if not task:
        console.print(f"[red]❌ Task with ID '{task_id}' not found.[/red]")
        raise typer.Exit(1)

    # Create detailed view
    priority_icon = PRIORITY_ICONS[task.priority]
    priority_color = PRIORITY_COLORS[task.priority]
    status_icon = STATUS_ICONS[task.status]
    status_color = STATUS_COLORS[task.status]

    # Main info panel
    milestone_text = "🏁 Yes" if task.is_milestone else "No"
    info_content = f"""[bold]Title:[/bold] {task.title}
[bold]Category:[/bold] {task.category}
[bold]Priority:[/bold] {priority_icon} [{priority_color}]{(task.priority if isinstance(task.priority, str) else task.priority.value).title()}[/{priority_color}]
[bold]Status:[/bold] {status_icon} [{status_color}]{(task.status if isinstance(task.status, str) else task.status.value).replace("_", " ").title()}[/{status_color}]
[bold]Milestone:[/bold] {milestone_text}

[bold]Description:[/bold]
{task.description or "[dim]No description provided[/dim]"}

[bold]Tags:[/bold] {", ".join(task.tags) if task.tags else "[dim]No tags[/dim]"}
[bold]Due Date:[/bold] {format_datetime(task.due_date) if task.due_date else "[dim]No due date[/dim]"}
[bold]Created:[/bold] {format_datetime(task.created_at)}
[bold]Updated:[/bold] {format_datetime(task.updated_at)}
[bold]Completed:[/bold] {format_datetime(task.completed_at) if task.completed_at else "[dim]Not completed[/dim]"}"""

    # Check if overdue
    overdue_warning = ""
    if task.due_date and task.status not in (TaskStatus.DONE, TaskStatus.CANCELLED):
        now = datetime.now(UTC)
        # Handle timezone-aware comparison
        due_date = task.due_date
        if due_date.tzinfo is None:
            due_date = due_date.replace(tzinfo=UTC)

        if due_date < now:
            days_overdue = (now - due_date).days
            overdue_warning = f"\n[red]⚠️  OVERDUE by {days_overdue} day(s)[/red]"

    panel = Panel(
        info_content + overdue_warning,
        title=f"Task Details - {task.id[:8]}",
        title_align="left",
        border_style="blue",
        padding=(1, 2),
    )

    console.print(panel)


@app.command("update")
def update_task(task_id: str = typer.Argument(..., help="Task ID to update")):
    """Update task interactively."""

    # First, fetch the existing task
    async def fetch_task_func(service):
        return await service.get_task(task_id)

    import asyncio

    task = asyncio.run(run_with_service(fetch_task_func))

    if not task:
        console.print(f"[red]❌ Task with ID '{task_id}' not found.[/red]")
        raise typer.Exit(1)

    console.print(f"\n[bold blue]Update Task: {task.title}[/bold blue]")
    console.print("=" * 60)
    console.print("[dim]Leave blank to keep current value[/dim]\n")

    try:
        # Collect updates
        title = Prompt.ask(
            f"[bold]Title[/bold] [dim]({task.title})[/dim]", default="", console=console
        )
        description = Prompt.ask(
            f"[dim]Description[/dim] [dim]({task.description or 'No description'})[/dim]",
            default="",
            console=console,
        )
        category = Prompt.ask(
            f"[bold]Category[/bold] [dim]({task.category})[/dim]",
            default="",
            console=console,
        )

        # Status update
        console.print(
            f"\n[bold]Current status:[/bold] {STATUS_ICONS[task.status]} {(task.status if isinstance(task.status, str) else task.status.value).replace('_', ' ').title()}"
        )
        console.print("[bold]Status options:[/bold]")
        for i, status in enumerate(TaskStatus, 1):
            icon = STATUS_ICONS[status]
            color = STATUS_COLORS[status]
            console.print(
                f"  {i}. {icon} [{color}]{(status if isinstance(status, str) else status.value).replace('_', ' ').title()}[/{color}]"
            )

        status_choice = Prompt.ask(
            "Select new status (1-4, or blank to keep current)",
            choices=["1", "2", "3", "4", ""],
            default="",
            console=console,
        )
        new_status: Optional[TaskStatus] = (
            list(TaskStatus)[int(status_choice) - 1] if status_choice else None
        )

        # Priority update
        console.print(
            f"\n[bold]Current priority:[/bold] {PRIORITY_ICONS[task.priority]} {(task.priority if isinstance(task.priority, str) else task.priority.value).title()}"
        )
        console.print("[bold]Priority options:[/bold]")
        for i, priority_option in enumerate(TaskPriority, 1):
            icon = PRIORITY_ICONS[priority_option]
            color = PRIORITY_COLORS[priority_option]
            console.print(
                f"  {i}. {icon} [{color}]{(priority_option if isinstance(priority_option, str) else priority_option.value).title()}[/{color}]"
            )

        priority_choice = Prompt.ask(
            "Select new priority (1-4, or blank to keep current)",
            choices=["1", "2", "3", "4", ""],
            default="",
            console=console,
        )
        new_priority: Optional[TaskPriority] = (
            list(TaskPriority)[int(priority_choice) - 1] if priority_choice else None
        )

        # Tags update
        current_tags = ", ".join(task.tags) if task.tags else "No tags"
        tags_input = Prompt.ask(
            f"[dim]Tags (comma-separated)[/dim] [dim]({current_tags})[/dim]",
            default="",
            console=console,
        )
        tags = (
            [tag.strip() for tag in tags_input.split(",") if tag.strip()]
            if tags_input
            else None
        )

        # Due date update
        current_due = format_datetime(task.due_date) if task.due_date else "No due date"
        due_date_input = Prompt.ask(
            f"[dim]Due date (YYYY-MM-DD HH:MM)[/dim] [dim]({current_due})[/dim]",
            default="",
            console=console,
        )
        due_date = None
        if due_date_input:
            try:
                if " " in due_date_input:
                    due_date = datetime.strptime(due_date_input, "%Y-%m-%d %H:%M")
                else:
                    due_date = datetime.strptime(due_date_input, "%Y-%m-%d")
            except ValueError:
                console.print("[red]Invalid date format. Due date not updated.[/red]")

        # Milestone update
        current_milestone = "Yes" if task.is_milestone else "No"
        milestone_choice = Prompt.ask(
            f"[bold]Is this a milestone task?[/bold] [dim](current: {current_milestone})[/dim]",
            choices=["y", "n", ""],
            default="",
            console=console,
        )
        is_milestone = None
        if milestone_choice == "y":
            is_milestone = True
        elif milestone_choice == "n":
            is_milestone = False

        # Create update data (only include changed fields)
        update_data = TaskUpdate(
            title=title if title else None,
            description=description if description else None,
            category_id=category if category else None,
            status=new_status,
            priority=new_priority,
            tags=tags,
            due_date=due_date,
            is_milestone=is_milestone,
        )

        # Update task
        async def update_task_func(service):
            return await service.update_task(task_id, update_data)

        updated_task = asyncio.run(run_with_service(update_task_func))

        if updated_task:
            console.print("\n[green]✅ Task updated successfully![/green]")
        else:
            console.print("\n[red]❌ Failed to update task.[/red]")
            raise typer.Exit(1)

    except TaskValidationError as e:
        console.print(f"[red]❌ Validation Error: {e}[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]❌ Error updating task: {e}[/red]")
        raise typer.Exit(1)


@app.command("delete")
def delete_task(
    task_id: str = typer.Argument(..., help="Task ID to delete"),
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation"),
):
    """Delete a task with confirmation."""

    # First, fetch the task to show what's being deleted
    async def fetch_task_func(service):
        return await service.get_task(task_id)

    import asyncio

    task = asyncio.run(run_with_service(fetch_task_func))

    if not task:
        console.print(f"[red]❌ Task with ID '{task_id}' not found.[/red]")
        raise typer.Exit(1)

    # Show task info
    console.print("\n[bold red]Delete Task[/bold red]")
    console.print(f"[bold]Title:[/bold] {task.title}")
    console.print(f"[bold]Category:[/bold] {task.category}")
    console.print(
        f"[bold]Status:[/bold] {(task.status if isinstance(task.status, str) else task.status.value).replace('_', ' ').title()}"
    )

    # Confirm deletion
    if not force:
        if not Confirm.ask(
            "\n[red]Are you sure you want to delete this task?[/red]", console=console
        ):
            console.print("[yellow]Task deletion cancelled.[/yellow]")
            return

    # Delete task
    async def delete_task_func(service):
        return await service.delete_task(task_id)

    success = asyncio.run(run_with_service(delete_task_func))

    if success:
        console.print("[green]✅ Task deleted successfully.[/green]")
    else:
        console.print("[red]❌ Failed to delete task.[/red]")
        raise typer.Exit(1)


@app.command("export")
def export_tasks(
    format: str = typer.Option(
        "json", "--format", "-f", help="Export format (json/csv)"
    ),
    output: str = typer.Option(
        "tasks", "--output", "-o", help="Output filename (without extension)"
    ),
    status: Optional[str] = typer.Option(
        None, "--status", "-s", help="Filter by status"
    ),
    include_completed: bool = typer.Option(
        True, "--include-completed", help="Include completed tasks"
    ),
):
    """Export tasks to JSON or CSV."""

    if format not in ["json", "csv"]:
        console.print(f"[red]❌ Invalid format: {format}. Use 'json' or 'csv'.[/red]")
        raise typer.Exit(1)

    # Generate filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{output}_{timestamp}.{format}"
    file_path = Path(filename)

    async def export_tasks_func(service):
        if format == "json":
            return await service.export_tasks_to_json(file_path, include_completed)
        else:
            return await service.export_tasks_to_csv(file_path, include_completed)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(f"Exporting tasks to {format.upper()}...", total=None)

        import asyncio

        success = asyncio.run(run_with_service(export_tasks_func))

    if success:
        console.print(f"[green]✅ Tasks exported successfully to: {filename}[/green]")
    else:
        console.print("[red]❌ Failed to export tasks.[/red]")
        raise typer.Exit(1)


@app.command("stats")
def show_stats():
    """Display task statistics and dashboard."""

    import asyncio

    stats = asyncio.run(run_with_service(lambda service: service.get_task_statistics()))

    # Overview stats
    overview_table = Table(title="Task Overview", box=box.ROUNDED)
    overview_table.add_column("Metric", style="bold cyan")
    overview_table.add_column("Count", justify="right", style="bold")
    overview_table.add_column("Percentage", justify="right")

    total = stats.total_tasks
    overview_table.add_row("Total Tasks", str(total), "100.0%")
    overview_table.add_row(
        "Completed", str(stats.completed_tasks), f"{stats.completion_rate:.1f}%"
    )
    overview_table.add_row(
        "Overdue",
        str(stats.overdue_tasks),
        f"{(stats.overdue_tasks / total * 100):.1f}%" if total > 0 else "0.0%",
    )
    overview_table.add_row(
        "Avg. Completion Time", f"{stats.avg_completion_time_days:.1f} days", "-"
    )

    # Status breakdown
    status_table = Table(title="By Status", box=box.ROUNDED)
    status_table.add_column("Status", style="bold")
    status_table.add_column("Count", justify="right")
    status_table.add_column("Percentage", justify="right")

    for status in TaskStatus:
        count = stats.by_status.get(status, 0)
        icon = STATUS_ICONS[status]
        color = STATUS_COLORS[status]
        percentage = f"{(count / total * 100):.1f}%" if total > 0 else "0.0%"
        status_table.add_row(
            f"{icon} [{color}]{(status if isinstance(status, str) else status.value).replace('_', ' ').title()}[/{color}]",
            str(count),
            percentage,
        )

    # Priority breakdown
    priority_table = Table(title="By Priority", box=box.ROUNDED)
    priority_table.add_column("Priority", style="bold")
    priority_table.add_column("Count", justify="right")
    priority_table.add_column("Percentage", justify="right")

    for priority in TaskPriority:
        count = stats.by_priority.get(priority, 0)
        icon = PRIORITY_ICONS[priority]
        color = PRIORITY_COLORS[priority]
        percentage = f"{(count / total * 100):.1f}%" if total > 0 else "0.0%"
        priority_table.add_row(
            f"{icon} [{color}]{(priority if isinstance(priority, str) else priority.value).title()}[/{color}]",
            str(count),
            percentage,
        )

    # Categories
    category_table = Table(title="Top Categories", box=box.ROUNDED)
    category_table.add_column("Category", style="bold cyan")
    category_table.add_column("Count", justify="right")

    # Sort categories by count and take top 10
    sorted_categories = sorted(
        stats.by_category.items(), key=lambda x: x[1], reverse=True
    )[:10]
    for category, count in sorted_categories:
        category_table.add_row(category, str(count))

    # Display all tables
    console.print(overview_table)
    console.print()

    # Use columns for better layout
    columns = Columns([status_table, priority_table], equal=True, expand=True)
    console.print(columns)
    console.print()
    console.print(category_table)


@app.command("search")
def search_tasks(
    query: str = typer.Argument(..., help="Search query"),
    limit: int = typer.Option(20, "--limit", "-l", help="Maximum number of results"),
):
    """Search tasks by title, description, or tags."""

    async def search_tasks_func(service):
        tasks = await service.search_tasks(query)
        # Apply limit manually
        return tasks[:limit]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(f"Searching for '{query}'...", total=None)

        import asyncio

        tasks = asyncio.run(run_with_service(search_tasks_func))

    if not tasks:
        console.print(f"[yellow]No tasks found matching '{query}'.[/yellow]")
        return

    # Create search results table
    table = Table(
        title=f"Search Results for '{query}' ({len(tasks)} found)",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
    )

    table.add_column("ID", style="dim", width=8)
    table.add_column("Title", min_width=25)
    table.add_column("Category", style="cyan")
    table.add_column("Priority", justify="center", width=10)
    table.add_column("Status", justify="center", width=12)
    table.add_column("Due Date", justify="center", width=12)

    for task in tasks:
        # Highlight search terms in title
        title_with_highlight = task.title
        if query.lower() in task.title.lower():
            # Simple highlighting - in a real app you might use more sophisticated highlighting
            title_with_highlight = task.title.replace(
                query, f"[bold yellow]{query}[/bold yellow]"
            )

        # Format priority and status
        priority_icon = PRIORITY_ICONS[task.priority]
        priority_color = PRIORITY_COLORS[task.priority]
        priority_text = f"{priority_icon} [{priority_color}]{(task.priority if isinstance(task.priority, str) else task.priority.value).title()}[/{priority_color}]"

        status_icon = STATUS_ICONS[task.status]
        status_color = STATUS_COLORS[task.status]
        status_text = f"{status_icon} [{status_color}]{(task.status if isinstance(task.status, str) else task.status.value).replace('_', ' ').title()}[/{status_color}]"

        table.add_row(
            task.id[:8],
            title_with_highlight,
            task.category,
            priority_text,
            status_text,
            format_date(task.due_date),
        )

    console.print(table)


if __name__ == "__main__":
    app()
