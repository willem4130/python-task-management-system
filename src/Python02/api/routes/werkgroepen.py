"""Werkgroep API endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ...database.session import get_db
from ...database.models import Werkgroep
from ...models.schemas.werkgroep import (
    WerkgroepCreate,
    WerkgroepUpdate,
    WerkgroepResponse,
)

router = APIRouter(prefix="/api/werkgroepen", tags=["werkgroepen"])


@router.get("/", response_model=List[WerkgroepResponse])
async def get_werkgroepen(
    user_id: Optional[str] = None, db: AsyncSession = Depends(get_db)
):
    """Get all werkgroepen, optionally filtered by user."""
    query = select(Werkgroep).where(Werkgroep.is_active)
    if user_id:
        query = query.where(Werkgroep.user_id == user_id)

    result = await db.execute(query)
    werkgroepen = result.scalars().all()
    return werkgroepen


@router.get("/{werkgroep_id}", response_model=WerkgroepResponse)
async def get_werkgroep(werkgroep_id: str, db: AsyncSession = Depends(get_db)):
    """Get werkgroep by ID."""
    result = await db.execute(
        select(Werkgroep)
        .where(Werkgroep.id == werkgroep_id)
        .options(selectinload(Werkgroep.tasks))
    )
    werkgroep = result.scalar_one_or_none()
    if not werkgroep:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Werkgroep not found"
        )
    return werkgroep


@router.post("/", response_model=WerkgroepResponse, status_code=status.HTTP_201_CREATED)
async def create_werkgroep(
    werkgroep_data: WerkgroepCreate, db: AsyncSession = Depends(get_db)
):
    """Create new werkgroep."""
    werkgroep = Werkgroep(**werkgroep_data.model_dump())
    db.add(werkgroep)
    await db.commit()
    await db.refresh(werkgroep)
    return werkgroep


@router.put("/{werkgroep_id}", response_model=WerkgroepResponse)
async def update_werkgroep(
    werkgroep_id: str,
    werkgroep_data: WerkgroepUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update werkgroep."""
    result = await db.execute(select(Werkgroep).where(Werkgroep.id == werkgroep_id))
    werkgroep = result.scalar_one_or_none()
    if not werkgroep:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Werkgroep not found"
        )

    for field, value in werkgroep_data.model_dump(exclude_unset=True).items():
        setattr(werkgroep, field, value)

    await db.commit()
    await db.refresh(werkgroep)
    return werkgroep


@router.delete("/{werkgroep_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_werkgroep(werkgroep_id: str, db: AsyncSession = Depends(get_db)):
    """Delete werkgroep (soft delete)."""
    result = await db.execute(select(Werkgroep).where(Werkgroep.id == werkgroep_id))
    werkgroep = result.scalar_one_or_none()
    if not werkgroep:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Werkgroep not found"
        )

    werkgroep.is_active = False
    await db.commit()
    return None
