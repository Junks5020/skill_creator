"""Pydantic schemas for Skills Creator API."""

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.db_models import (
    EnhancementMode,
    JobStatus,
    MergeMode,
    SourceType,
    TargetPlatform,
)


# Base schemas
class ProjectBase(BaseModel):
    """Base project schema."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class ProjectCreate(ProjectBase):
    """Project creation schema."""

    pass


class ProjectUpdate(BaseModel):
    """Project update schema."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class ProjectResponse(ProjectBase):
    """Project response schema."""

    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Configuration schemas
class ConfigurationBase(BaseModel):
    """Base configuration schema."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    source_type: SourceType
    config_json: dict[str, Any]


class ConfigurationCreate(ConfigurationBase):
    """Configuration creation schema."""

    project_id: UUID


class ConfigurationUpdate(BaseModel):
    """Configuration update schema."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    config_json: Optional[dict[str, Any]] = None


class ConfigurationResponse(ConfigurationBase):
    """Configuration response schema."""

    id: UUID
    project_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Scraping job schemas
class ScrapingJobBase(BaseModel):
    """Base scraping job schema."""

    source_type: SourceType
    total_pages: Optional[int] = None


class ScrapingJobCreate(ScrapingJobBase):
    """Scraping job creation schema."""

    project_id: UUID
    configuration_id: Optional[UUID] = None


class ScrapingJobUpdate(BaseModel):
    """Scraping job update schema."""

    status: Optional[JobStatus] = None
    progress: Optional[int] = None
    total_pages: Optional[int] = None
    error_message: Optional[str] = None


class ScrapingJobResponse(ScrapingJobBase):
    """Scraping job response schema."""

    id: UUID
    project_id: UUID
    configuration_id: Optional[UUID]
    status: JobStatus
    progress: int
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Scraped content schemas
class ScrapedContentBase(BaseModel):
    """Base scraped content schema."""

    url: Optional[str] = None
    title: Optional[str] = None
    content: str
    category: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class ScrapedContentCreate(ScrapedContentBase):
    """Scraped content creation schema."""

    job_id: UUID


class ScrapedContentResponse(ScrapedContentBase):
    """Scraped content response schema."""

    id: UUID
    job_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# Enhancement job schemas
class EnhancementJobBase(BaseModel):
    """Base enhancement job schema."""

    enhancement_mode: EnhancementMode = EnhancementMode.AUTO


class EnhancementJobCreate(EnhancementJobBase):
    """Enhancement job creation schema."""

    project_id: UUID
    scraping_job_id: Optional[UUID] = None


class EnhancementJobUpdate(BaseModel):
    """Enhancement job update schema."""

    status: Optional[JobStatus] = None
    progress: Optional[int] = None
    error_message: Optional[str] = None


class EnhancementJobResponse(EnhancementJobBase):
    """Enhancement job response schema."""

    id: UUID
    project_id: UUID
    scraping_job_id: Optional[UUID]
    status: JobStatus
    progress: int
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Skill schemas
class SkillBase(BaseModel):
    """Base skill schema."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    skill_content: str
    metadata: Optional[dict[str, Any]] = None
    target_platform: TargetPlatform = TargetPlatform.CLAUDE


class SkillCreate(SkillBase):
    """Skill creation schema."""

    project_id: UUID
    enhancement_job_id: Optional[UUID] = None


class SkillUpdate(BaseModel):
    """Skill update schema."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    skill_content: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None
    package_path: Optional[str] = None


class SkillResponse(SkillBase):
    """Skill response schema."""

    id: UUID
    project_id: UUID
    enhancement_job_id: Optional[UUID]
    package_path: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Skill file schemas
class SkillFileBase(BaseModel):
    """Base skill file schema."""

    file_path: str
    content: str
    file_type: Optional[str] = None


class SkillFileCreate(SkillFileBase):
    """Skill file creation schema."""

    skill_id: UUID


class SkillFileResponse(SkillFileBase):
    """Skill file response schema."""

    id: UUID
    skill_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# Activity log schemas
class ActivityLogBase(BaseModel):
    """Base activity log schema."""

    action: str
    job_id: Optional[UUID] = None
    job_type: Optional[str] = None
    details: Optional[dict[str, Any]] = None


class ActivityLogCreate(ActivityLogBase):
    """Activity log creation schema."""

    project_id: UUID


class ActivityLogResponse(ActivityLogBase):
    """Activity log response schema."""

    id: UUID
    project_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# Workflow schemas
class StartScrapingRequest(BaseModel):
    """Request to start scraping."""

    project_id: UUID
    configuration_id: Optional[UUID] = None
    config_json: Optional[dict[str, Any]] = None
    source_type: SourceType


class StartEnhancementRequest(BaseModel):
    """Request to start enhancement."""

    project_id: UUID
    scraping_job_id: UUID
    enhancement_mode: EnhancementMode = EnhancementMode.AUTO


class PackageSkillRequest(BaseModel):
    """Request to package skill."""

    skill_id: UUID
    target_platform: TargetPlatform = TargetPlatform.CLAUDE


# List response schemas
class ProjectListResponse(BaseModel):
    """Project list response."""

    items: list[ProjectResponse]
    total: int
    page: int
    page_size: int


class ConfigurationListResponse(BaseModel):
    """Configuration list response."""

    items: list[ConfigurationResponse]
    total: int
    page: int
    page_size: int


class ScrapingJobListResponse(BaseModel):
    """Scraping job list response."""

    items: list[ScrapingJobResponse]
    total: int
    page: int
    page_size: int


class SkillListResponse(BaseModel):
    """Skill list response."""

    items: list[SkillResponse]
    total: int
    page: int
    page_size: int
