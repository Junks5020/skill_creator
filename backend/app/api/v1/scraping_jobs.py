"""Scraping job API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.db_models import Project, ScrapingJob
from app.models.schemas import (
    ScrapingJobCreate,
    ScrapingJobListResponse,
    ScrapingJobResponse,
    ScrapingJobUpdate,
)

router = APIRouter(prefix="/scraping-jobs", tags=["scraping-jobs"])


@router.post("", response_model=ScrapingJobResponse, status_code=201)
async def create_scraping_job(
    job: ScrapingJobCreate,
    db: AsyncSession = Depends(get_db),
) -> ScrapingJobResponse:
    """Create a new scraping job."""
    # Check if project exists
    result = await db.execute(select(Project).where(Project.id == job.project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    db_job = ScrapingJob(**job.model_dump())
    db.add(db_job)
    await db.commit()
    await db.refresh(db_job)
    return ScrapingJobResponse.model_validate(db_job)


@router.get("", response_model=ScrapingJobListResponse)
async def list_scraping_jobs(
    project_id: UUID | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> ScrapingJobListResponse:
    """List scraping jobs with optional project filter."""
    query = select(ScrapingJob)
    if project_id:
        query = query.where(ScrapingJob.project_id == project_id)

    # Get total count
    count_query = select(func.count(ScrapingJob.id))
    if project_id:
        count_query = count_query.where(ScrapingJob.project_id == project_id)
    count_result = await db.execute(count_query)
    total = count_result.scalar_one()

    # Get paginated results
    offset = (page - 1) * page_size
    result = await db.execute(
        query.order_by(ScrapingJob.created_at.desc()).offset(offset).limit(page_size)
    )
    jobs = result.scalars().all()

    return ScrapingJobListResponse(
        items=[ScrapingJobResponse.model_validate(j) for j in jobs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{job_id}", response_model=ScrapingJobResponse)
async def get_scraping_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> ScrapingJobResponse:
    """Get a scraping job by ID."""
    result = await db.execute(select(ScrapingJob).where(ScrapingJob.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    return ScrapingJobResponse.model_validate(job)


@router.patch("/{job_id}", response_model=ScrapingJobResponse)
async def update_scraping_job(
    job_id: UUID,
    job_update: ScrapingJobUpdate,
    db: AsyncSession = Depends(get_db),
) -> ScrapingJobResponse:
    """Update a scraping job."""
    result = await db.execute(select(ScrapingJob).where(ScrapingJob.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")

    update_data = job_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(job, field, value)

    await db.commit()
    await db.refresh(job)
    return ScrapingJobResponse.model_validate(job)


@router.delete("/{job_id}", status_code=204)
async def delete_scraping_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a scraping job."""
    result = await db.execute(select(ScrapingJob).where(ScrapingJob.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")

    await db.delete(job)
    await db.commit()
