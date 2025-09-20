"""Repository pattern for database operations."""

from typing import Generic, TypeVar, Type, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func
from sqlalchemy.exc import IntegrityError
from src.Python02.database.base import BaseModel


T = TypeVar("T", bound=BaseModel)


class BaseRepository(Generic[T]):
    """Base repository with common database operations."""

    def __init__(self, session: AsyncSession, model: Type[T]):
        self.session = session
        self.model = model

    async def create(self, **kwargs) -> T:
        """Create a new record."""
        try:
            instance = self.model(**kwargs)
            self.session.add(instance)
            await self.session.flush()
            await self.session.refresh(instance)
            return instance
        except IntegrityError as e:
            await self.session.rollback()
            raise ValueError(f"Failed to create {self.model.__name__}: {str(e)}")

    async def get_by_id(self, id: int) -> Optional[T]:
        """Get record by ID."""
        result = await self.session.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self, limit: int = 100, offset: int = 0, order_by: str = "id"
    ) -> list[T]:
        """Get all records with pagination."""
        query = select(self.model)

        # Add ordering
        if hasattr(self.model, order_by):
            query = query.order_by(getattr(self.model, order_by))

        query = query.offset(offset).limit(limit)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update(self, id: int, **kwargs) -> Optional[T]:
        """Update record by ID."""
        try:
            result = await self.session.execute(
                update(self.model)
                .where(self.model.id == id)
                .values(**kwargs)
                .returning(self.model)
            )

            updated_record = result.scalar_one_or_none()
            if updated_record:
                await self.session.refresh(updated_record)
            return updated_record
        except IntegrityError as e:
            await self.session.rollback()
            raise ValueError(f"Failed to update {self.model.__name__}: {str(e)}")

    async def delete(self, id: int) -> bool:
        """Delete record by ID."""
        result = await self.session.execute(
            delete(self.model).where(self.model.id == id)
        )
        return result.rowcount > 0

    async def count(self) -> int:
        """Count total records."""
        result = await self.session.execute(select(func.count(self.model.id)))
        return result.scalar() or 0

    async def exists(self, **kwargs) -> bool:
        """Check if record exists with given criteria."""
        query = select(self.model)
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.where(getattr(self.model, key) == value)

        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None
