"""Configuration API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.db_models import Configuration, Project
from app.models.schemas import (
    ConfigurationCreate,
    ConfigurationListResponse,
    ConfigurationResponse,
    ConfigurationUpdate,
)

router = APIRouter(prefix="/configurations", tags=["configurations"])


@router.post("", response_model=ConfigurationResponse, status_code=201)
async def create_configuration(
    config: ConfigurationCreate,
    db: AsyncSession = Depends(get_db),
) -> ConfigurationResponse:
    """Create a new configuration."""
    # Check if project exists
    result = await db.execute(select(Project).where(Project.id == config.project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    db_config = Configuration(**config.model_dump())
    db.add(db_config)
    await db.commit()
    await db.refresh(db_config)
    return ConfigurationResponse.model_validate(db_config)


@router.get("", response_model=ConfigurationListResponse)
async def list_configurations(
    project_id: UUID | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> ConfigurationListResponse:
    """List configurations with optional project filter."""
    query = select(Configuration)
    if project_id:
        query = query.where(Configuration.project_id == project_id)

    # Get total count
    count_query = select(func.count(Configuration.id))
    if project_id:
        count_query = count_query.where(Configuration.project_id == project_id)
    count_result = await db.execute(count_query)
    total = count_result.scalar_one()

    # Get paginated results
    offset = (page - 1) * page_size
    result = await db.execute(
        query.order_by(Configuration.created_at.desc()).offset(offset).limit(page_size)
    )
    configs = result.scalars().all()

    return ConfigurationListResponse(
        items=[ConfigurationResponse.model_validate(c) for c in configs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{config_id}", response_model=ConfigurationResponse)
async def get_configuration(
    config_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> ConfigurationResponse:
    """Get a configuration by ID."""
    result = await db.execute(select(Configuration).where(Configuration.id == config_id))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="Configuration not found")
    return ConfigurationResponse.model_validate(config)


@router.patch("/{config_id}", response_model=ConfigurationResponse)
async def update_configuration(
    config_id: UUID,
    config_update: ConfigurationUpdate,
    db: AsyncSession = Depends(get_db),
) -> ConfigurationResponse:
    """Update a configuration."""
    result = await db.execute(select(Configuration).where(Configuration.id == config_id))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="Configuration not found")

    update_data = config_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)

    await db.commit()
    await db.refresh(config)
    return ConfigurationResponse.model_validate(config)


@router.delete("/{config_id}", status_code=204)
async def delete_configuration(
    config_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a configuration."""
    result = await db.execute(select(Configuration).where(Configuration.id == config_id))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="Configuration not found")

    await db.delete(config)
    await db.commit()
