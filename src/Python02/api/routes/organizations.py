"""Organization API endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError

from ...database.session import get_db
from ...database.models import Organization
from ...models.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
)

router = APIRouter(prefix="/api/organizations", tags=["organizations"])


@router.get("/", response_model=List[OrganizationResponse])
async def get_organizations(db: AsyncSession = Depends(get_db)):
    """Get all organizations."""
    result = await db.execute(select(Organization).where(Organization.is_active))
    organizations = result.scalars().all()
    return organizations


@router.get("/{org_id}", response_model=OrganizationResponse)
async def get_organization(org_id: str, db: AsyncSession = Depends(get_db)):
    """Get organization by ID."""
    result = await db.execute(
        select(Organization)
        .where(Organization.id == org_id)
        .options(selectinload(Organization.projects))
    )
    organization = result.scalar_one_or_none()
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )
    return organization


@router.post(
    "/", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED
)
async def create_organization(
    org_data: OrganizationCreate, db: AsyncSession = Depends(get_db)
):
    """Create new organization."""
    # Check for duplicate name
    name_result = await db.execute(
        select(Organization).where(Organization.name == org_data.name)
    )
    if name_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with name '{org_data.name}' already exists",
        )

    # Check for duplicate code
    code_result = await db.execute(
        select(Organization).where(Organization.code == org_data.code)
    )
    if code_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with code '{org_data.code}' already exists",
        )

    try:
        organization = Organization(**org_data.model_dump())
        db.add(organization)
        await db.commit()
        await db.refresh(organization)
        return organization
    except IntegrityError as e:
        await db.rollback()
        if "UNIQUE constraint failed: organizations.name" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with name '{org_data.name}' already exists",
            )
        elif "UNIQUE constraint failed: organizations.code" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with code '{org_data.code}' already exists",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization creation failed due to constraint violation",
            )


@router.put("/{org_id}", response_model=OrganizationResponse)
async def update_organization(
    org_id: str, org_data: OrganizationUpdate, db: AsyncSession = Depends(get_db)
):
    """Update organization."""
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    organization = result.scalar_one_or_none()
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )

    update_data = org_data.model_dump(exclude_unset=True)

    # Check for duplicate name if name is being updated
    if "name" in update_data and update_data["name"] != organization.name:
        name_result = await db.execute(
            select(Organization).where(
                Organization.name == update_data["name"], Organization.id != org_id
            )
        )
        if name_result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with name '{update_data['name']}' already exists",
            )

    # Check for duplicate code if code is being updated
    if "code" in update_data and update_data["code"] != organization.code:
        code_result = await db.execute(
            select(Organization).where(
                Organization.code == update_data["code"], Organization.id != org_id
            )
        )
        if code_result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with code '{update_data['code']}' already exists",
            )

    try:
        for field, value in update_data.items():
            setattr(organization, field, value)

        await db.commit()
        await db.refresh(organization)
        return organization
    except IntegrityError as e:
        await db.rollback()
        if "UNIQUE constraint failed: organizations.name" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with name '{update_data.get('name', organization.name)}' already exists",
            )
        elif "UNIQUE constraint failed: organizations.code" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with code '{update_data.get('code', organization.code)}' already exists",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization update failed due to constraint violation",
            )


@router.delete("/{org_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_organization(org_id: str, db: AsyncSession = Depends(get_db)):
    """Delete organization (soft delete)."""
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    organization = result.scalar_one_or_none()
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )

    organization.is_active = False
    await db.commit()
    return None
