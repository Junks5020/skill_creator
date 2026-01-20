"""Workflow endpoints for scraping, enhancement, and packaging."""

import json
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models.db_models import (
    Configuration,
    EnhancementJob,
    EnhancementMode,
    JobStatus,
    ScrapingJob,
    Skill,
    SkillFile,
    SourceType,
    TargetPlatform,
)
from app.services.enhancer import execute_enhancement_job
from app.services.scraper import execute_scraping_job
from app.services.workflow import WorkflowService

router = APIRouter(prefix="/workflow", tags=["workflow"])


# Request models
class StartScrapingRequest(BaseModel):
    """Request to start a scraping job."""

    project_id: UUID
    source_type: SourceType
    config_json: dict[str, Any] | None = None


class StartEnhancementRequest(BaseModel):
    """Request to start an enhancement job."""

    project_id: UUID
    scraping_job_id: UUID
    enhancement_mode: EnhancementMode = EnhancementMode.AUTO


class PackageSkillRequest(BaseModel):
    """Request to package a skill."""

    skill_id: UUID


class FullWorkflowRequest(BaseModel):
    """Request to execute the complete workflow."""

    project_id: UUID
    config_id: UUID
    enhancement_mode: EnhancementMode = EnhancementMode.AUTO
    target_platform: TargetPlatform = TargetPlatform.CLAUDE


# SSE helper
async def sse_generator(events):
    """Generate SSE formatted events."""
    async for event in events:
        event_type = event.pop("type", "message")
        data = json.dumps(event)
        yield f"event: {event_type}\ndata: {data}\n\n"


# Scraping endpoints
@router.post("/scrape/start")
async def start_scraping(
    request: StartScrapingRequest,
    session: AsyncSession = Depends(get_session),
):
    """Start a new scraping job."""
    # Create configuration if provided
    config_id = None
    if request.config_json:
        config = Configuration(
            project_id=request.project_id,
            source_type=request.source_type,
            config_json=request.config_json,
        )
        session.add(config)
        await session.flush()
        config_id = config.id

    # Create scraping job
    job = ScrapingJob(
        project_id=request.project_id,
        configuration_id=config_id,
        source_type=request.source_type,
        status=JobStatus.PENDING,
        progress=0,
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)

    return {
        "id": job.id,
        "project_id": job.project_id,
        "source_type": job.source_type,
        "status": job.status,
        "created_at": job.created_at,
    }


@router.post("/scrape/{job_id}/execute")
async def execute_scraping(job_id: UUID):
    """Execute a scraping job with SSE streaming."""
    return StreamingResponse(
        sse_generator(execute_scraping_job(job_id)),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/scrape/{job_id}/status")
async def get_scraping_status(
    job_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    """Get scraping job status."""
    job = await session.get(ScrapingJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "id": job.id,
        "status": job.status,
        "progress": job.progress,
        "total_pages": job.total_pages,
        "error_message": job.error_message,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
    }


# Enhancement endpoints
@router.post("/enhance/start")
async def start_enhancement(
    request: StartEnhancementRequest,
    session: AsyncSession = Depends(get_session),
):
    """Start a new enhancement job."""
    # Verify scraping job exists and is completed
    scraping_job = await session.get(ScrapingJob, request.scraping_job_id)
    if not scraping_job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    if scraping_job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=400, detail="Scraping job must be completed first"
        )

    # Create enhancement job
    job = EnhancementJob(
        project_id=request.project_id,
        scraping_job_id=request.scraping_job_id,
        enhancement_mode=request.enhancement_mode,
        status=JobStatus.PENDING,
        progress=0,
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)

    return {
        "id": job.id,
        "project_id": job.project_id,
        "scraping_job_id": job.scraping_job_id,
        "enhancement_mode": job.enhancement_mode,
        "status": job.status,
        "created_at": job.created_at,
    }


@router.post("/enhance/{job_id}/execute")
async def execute_enhancement(job_id: UUID):
    """Execute an enhancement job with SSE streaming."""
    return StreamingResponse(
        sse_generator(execute_enhancement_job(job_id)),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/enhance/{job_id}/status")
async def get_enhancement_status(
    job_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    """Get enhancement job status."""
    job = await session.get(EnhancementJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "id": job.id,
        "status": job.status,
        "progress": job.progress,
        "error_message": job.error_message,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
    }


# Packaging endpoints
@router.post("/package")
async def package_skill(
    request: PackageSkillRequest,
    session: AsyncSession = Depends(get_session),
):
    """Package a skill for deployment."""
    # Get skill
    skill = await session.get(Skill, request.skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    # Get skill files
    result = await session.execute(
        select(SkillFile).where(SkillFile.skill_id == request.skill_id)
    )
    files = result.scalars().all()

    # Create package info
    package_info = {
        "skill_id": str(skill.id),
        "name": skill.name,
        "description": skill.description,
        "platform": skill.target_platform,
        "files": [
            {
                "path": f.file_path,
                "type": f.file_type,
                "size": len(f.content) if f.content else 0,
            }
            for f in files
        ],
        "created_at": skill.created_at.isoformat(),
    }

    # Update skill with package path
    skill.package_path = f"output/{skill.name}.zip"
    await session.commit()

    return package_info


@router.get("/package/{skill_id}/download")
async def download_skill_package(
    skill_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    """Download skill package."""
    # Get skill
    skill = await session.get(Skill, skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    # Get skill files
    result = await session.execute(
        select(SkillFile).where(SkillFile.skill_id == skill_id)
    )
    files = result.scalars().all()

    if not files:
        raise HTTPException(status_code=404, detail="No files found for this skill")

    # For demo, return file list
    # In production, create actual ZIP file
    return {
        "skill_id": str(skill.id),
        "name": skill.name,
        "files": [
            {
                "path": f.file_path,
                "content": f.content[:500] + "..." if len(f.content) > 500 else f.content,
            }
            for f in files
        ],
    }


# Full workflow endpoint
@router.post("/execute/full")
async def execute_full_workflow(
    request: FullWorkflowRequest,
    session: AsyncSession = Depends(get_session),
):
    """Execute the complete 5-step workflow with SSE streaming.

    Steps:
    1. Configuration - Load project configuration
    2. Scraping - Extract content from sources
    3. Analysis - Analyze and categorize content
    4. Enhancement - AI-powered content improvement
    5. Packaging - Create deployable skill package
    """
    workflow = WorkflowService(session)

    return StreamingResponse(
        sse_generator(
            workflow.execute_full_workflow(
                project_id=request.project_id,
                config_id=request.config_id,
                enhancement_mode=request.enhancement_mode,
                target_platform=request.target_platform,
            )
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

