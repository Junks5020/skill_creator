"""Database models for Skills Creator."""

import enum
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class SourceType(str, enum.Enum):
    """Source type enumeration."""

    DOCUMENTATION = "documentation"
    GITHUB = "github"
    PDF = "pdf"
    UNIFIED = "unified"


class JobStatus(str, enum.Enum):
    """Job status enumeration."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class MergeMode(str, enum.Enum):
    """Merge mode enumeration."""

    RULE_BASED = "rule-based"
    CLAUDE_ENHANCED = "claude-enhanced"
    SIMPLE = "simple"


class EnhancementMode(str, enum.Enum):
    """Enhancement mode enumeration."""

    AUTO = "AUTO"
    API = "API"
    LOCAL = "LOCAL"
    NONE = "NONE"


class TargetPlatform(str, enum.Enum):
    """Target platform enumeration."""

    CLAUDE = "claude"
    GEMINI = "gemini"
    OPENAI = "openai"
    MARKDOWN = "markdown"


class Project(Base):
    """Project model."""

    __tablename__ = "projects"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    configurations: Mapped[list["Configuration"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    scraping_jobs: Mapped[list["ScrapingJob"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    enhancement_jobs: Mapped[list["EnhancementJob"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    skills: Mapped[list["Skill"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    activity_logs: Mapped[list["ActivityLog"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )


class Configuration(Base):
    """Configuration model."""

    __tablename__ = "configurations"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_type: Mapped[SourceType] = mapped_column(Enum(SourceType), nullable=False)
    config_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="configurations")
    scraping_jobs: Mapped[list["ScrapingJob"]] = relationship(
        back_populates="configuration"
    )


class ScrapingJob(Base):
    """Scraping job model."""

    __tablename__ = "scraping_jobs"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    configuration_id: Mapped[Optional[UUID]] = mapped_column(
        ForeignKey("configurations.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[JobStatus] = mapped_column(
        Enum(JobStatus), default=JobStatus.PENDING
    )
    source_type: Mapped[SourceType] = mapped_column(Enum(SourceType), nullable=False)
    progress: Mapped[int] = mapped_column(Integer, default=0)
    total_pages: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="scraping_jobs")
    configuration: Mapped[Optional["Configuration"]] = relationship(
        back_populates="scraping_jobs"
    )
    scraped_content: Mapped[list["ScrapedContent"]] = relationship(
        back_populates="job", cascade="all, delete-orphan"
    )
    enhancement_jobs: Mapped[list["EnhancementJob"]] = relationship(
        back_populates="scraping_job"
    )


class ScrapedContent(Base):
    """Scraped content model."""

    __tablename__ = "scraped_content"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    job_id: Mapped[UUID] = mapped_column(
        ForeignKey("scraping_jobs.id", ondelete="CASCADE")
    )
    url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    title: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    job: Mapped["ScrapingJob"] = relationship(back_populates="scraped_content")


class EnhancementJob(Base):
    """Enhancement job model."""

    __tablename__ = "enhancement_jobs"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    scraping_job_id: Mapped[Optional[UUID]] = mapped_column(
        ForeignKey("scraping_jobs.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[JobStatus] = mapped_column(
        Enum(JobStatus), default=JobStatus.PENDING
    )
    enhancement_mode: Mapped[EnhancementMode] = mapped_column(
        Enum(EnhancementMode), default=EnhancementMode.AUTO
    )
    progress: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="enhancement_jobs")
    scraping_job: Mapped[Optional["ScrapingJob"]] = relationship(
        back_populates="enhancement_jobs"
    )
    skills: Mapped[list["Skill"]] = relationship(back_populates="enhancement_job")


class Skill(Base):
    """Skill model."""

    __tablename__ = "skills"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    enhancement_job_id: Mapped[Optional[UUID]] = mapped_column(
        ForeignKey("enhancement_jobs.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    skill_content: Mapped[str] = mapped_column(Text, nullable=False)
    metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    target_platform: Mapped[TargetPlatform] = mapped_column(
        Enum(TargetPlatform), default=TargetPlatform.CLAUDE
    )
    package_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="skills")
    enhancement_job: Mapped[Optional["EnhancementJob"]] = relationship(
        back_populates="skills"
    )
    skill_files: Mapped[list["SkillFile"]] = relationship(
        back_populates="skill", cascade="all, delete-orphan"
    )
    packages: Mapped[list["SkillPackage"]] = relationship(
        back_populates="skill", cascade="all, delete-orphan"
    )


class SkillFile(Base):
    """Skill file model."""

    __tablename__ = "skill_files"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    skill_id: Mapped[UUID] = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"))
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    file_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    skill: Mapped["Skill"] = relationship(back_populates="skill_files")


class SkillPackage(Base):
    """Skill package model for tracking packaged skills."""

    __tablename__ = "skill_packages"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    skill_id: Mapped[UUID] = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"))
    package_name: Mapped[str] = mapped_column(String(255), nullable=False)
    package_format: Mapped[str] = mapped_column(String(50), nullable=False)  # zip, tar.gz
    target_platform: Mapped[TargetPlatform] = mapped_column(
        Enum(TargetPlatform), default=TargetPlatform.CLAUDE
    )
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    checksum: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    skill: Mapped["Skill"] = relationship(back_populates="packages")


class ActivityLog(Base):
    """Activity log model."""

    __tablename__ = "activity_logs"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    job_id: Mapped[Optional[UUID]] = mapped_column(nullable=True)
    job_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="activity_logs")
