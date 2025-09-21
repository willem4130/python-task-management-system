"""Statistics API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...database.session import get_db
from ...services.task_service import TaskService

router = APIRouter(prefix="/api/stats")


@router.get("/overview")
async def get_task_statistics(db: AsyncSession = Depends(get_db)):
    """Get comprehensive task statistics."""
    service = TaskService(db)
    stats = await service.get_task_statistics()

    return {
        "overview": {
            "total": stats.total_tasks,
            "completed": stats.completed_tasks,
            "overdue": stats.overdue_tasks,
            "avgCompletionTime": stats.avg_completion_time_days,
        },
        "byStatus": stats.by_status,
        "byPriority": stats.by_priority,
        "byCategory": stats.by_category,
    }


@router.get("/trends")
async def get_task_trends(db: AsyncSession = Depends(get_db)):
    """Get task completion trends over time."""
    service = TaskService(db)

    # Get tasks created in last 30 days
    from datetime import datetime, timedelta, UTC

    tasks = await service.list_tasks(limit=1000)

    # Calculate daily trends
    now = datetime.now(UTC)
    trends = {}
    for i in range(30):
        date = (now - timedelta(days=i)).date()
        trends[date.isoformat()] = {
            "created": 0,
            "completed": 0,
        }

    for task in tasks:
        created_date = task.created_at.date()
        if created_date.isoformat() in trends:
            trends[created_date.isoformat()]["created"] += 1

        if task.completed_at:
            completed_date = task.completed_at.date()
            if completed_date.isoformat() in trends:
                trends[completed_date.isoformat()]["completed"] += 1

    return {"trends": trends}
