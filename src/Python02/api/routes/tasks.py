"""Task API endpoints."""

from typing import Optional, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ...database.session import get_db
from ...services.task_service import TaskService, TaskValidationError
from ...models.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
)
from ...database.models.task import TaskStatus, TaskPriority

router = APIRouter(prefix="/api/tasks")


@router.get("/", response_model=List[TaskResponse])
async def list_tasks(
    status: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    werkgroep_id: Optional[str] = Query(None, description="Filter by werkgroep"),
    category_id: Optional[str] = Query(None, description="Filter by category"),
    owner_id: Optional[str] = Query(None, description="Filter by owner"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    db: AsyncSession = Depends(get_db),
):
    """List tasks with optional filters."""
    service = TaskService(db)
    tasks = await service.list_tasks(
        status=status,
        priority=priority,
        werkgroep_id=werkgroep_id,
        category_id=category_id,
        owner_id=owner_id,
        search=search,
        limit=limit,
        offset=offset,
    )
    return [TaskResponse.model_validate(task) for task in tasks]


@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new task."""
    service = TaskService(db)
    try:
        task = await service.create_task(task_data)
        return TaskResponse.model_validate(task)
    except TaskValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific task by ID."""
    service = TaskService(db)
    task = await service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse.model_validate(task)


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update an existing task."""
    service = TaskService(db)
    try:
        task = await service.update_task(task_id, task_data)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        return TaskResponse.model_validate(task)
    except TaskValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Delete a task."""
    service = TaskService(db)
    success = await service.delete_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")


@router.post("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Mark a task as completed."""
    service = TaskService(db)
    task_update = TaskUpdate(status=TaskStatus.DONE)
    task = await service.update_task(task_id, task_update)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse.model_validate(task)


@router.post("/export")
async def export_tasks(
    format: str = Query("json", description="Export format (json or csv)"),
    status: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    category: Optional[str] = Query(None, description="Filter by category"),
    db: AsyncSession = Depends(get_db),
):
    """Export tasks in specified format."""
    service = TaskService(db)
    tasks = await service.list_tasks(
        status=status,
        priority=priority,
        category_id=category,
    )

    if format == "csv":
        import csv
        import io

        output = io.StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=[
                "id",
                "title",
                "category",
                "priority",
                "status",
                "description",
                "tags",
                "due_date",
                "is_milestone",
                "created_at",
                "completed_at",
            ],
        )
        writer.writeheader()
        for task in tasks:
            writer.writerow(
                {
                    "id": str(task.id),
                    "title": task.title,
                    "category": task.category,
                    "priority": task.priority.value,
                    "status": task.status.value,
                    "description": task.description or "",
                    "tags": ",".join(task.tags) if task.tags else "",
                    "due_date": task.due_date.isoformat() if task.due_date else "",
                    "is_milestone": "Yes" if task.is_milestone else "No",
                    "created_at": task.created_at.isoformat(),
                    "completed_at": task.completed_at.isoformat()
                    if task.completed_at
                    else "",
                }
            )
        return {"format": "csv", "data": output.getvalue()}
    else:
        return {
            "format": "json",
            "data": [TaskResponse.model_validate(task).model_dump() for task in tasks],
        }
