"""Workflow orchestration service for the complete skill creation pipeline."""

from typing import Any, AsyncIterator
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import (
    Configuration,
    EnhancementJob,
    EnhancementMode,
    JobStatus,
    Project,
    ScrapingJob,
    Skill,
    SkillPackage,
    SourceType,
    TargetPlatform,
)
from app.services.enhancer import EnhancementService
from app.services.packager import PackagerService
from app.services.scraper import ScraperService


class WorkflowService:
    """Service for orchestrating the complete skill creation workflow.

    Workflow Steps:
    1. Configuration - Setup project and scraping parameters
    2. Scraping - Extract content from sources
    3. Analysis - Analyze and categorize content
    4. Enhancement - AI-powered content improvement
    5. Packaging - Create deployable skill package
    """

    def __init__(self, session: AsyncSession):
        self.session = session
        self.scraper = ScraperService(session)
        self.enhancer = EnhancementService(session)
        self.packager = PackagerService(session)

    async def execute_full_workflow(
        self,
        project_id: UUID,
        config_id: UUID,
        enhancement_mode: EnhancementMode = EnhancementMode.AUTO,
        target_platform: TargetPlatform = TargetPlatform.CLAUDE,
    ) -> AsyncIterator[dict[str, Any]]:
        """Execute the complete workflow from scraping to packaging.

        Args:
            project_id: Project UUID
            config_id: Configuration UUID
            enhancement_mode: AI enhancement mode
            target_platform: Target platform for packaging

        Yields:
            Progress events with type, step, and data
        """
        try:
            # Step 1: Get configuration
            yield {
                "type": "step",
                "step": 1,
                "name": "configuration",
                "status": "running",
                "message": "Loading configuration...",
            }

            config = await self.session.get(Configuration, config_id)
            if not config:
                yield {
                    "type": "error",
                    "message": "Configuration not found",
                }
                return

            yield {
                "type": "step",
                "step": 1,
                "name": "configuration",
                "status": "completed",
                "message": f"Configuration loaded: {config.name}",
            }

            # Step 2: Scraping
            yield {
                "type": "step",
                "step": 2,
                "name": "scraping",
                "status": "running",
                "message": "Starting content scraping...",
            }

            # Create scraping job
            scraping_job = ScrapingJob(
                project_id=project_id,
                configuration_id=config_id,
                source_type=config.source_type,
                status=JobStatus.PENDING,
            )
            self.session.add(scraping_job)
            await self.session.commit()
            await self.session.refresh(scraping_job)

            # Execute scraping
            scraping_complete = False
            async for event in self.scraper.scrape_documentation(
                scraping_job.id, config.config_data
            ):
                yield {
                    "type": "scraping",
                    "step": 2,
                    **event,
                }
                if event.get("type") == "complete":
                    scraping_complete = True

            if not scraping_complete:
                yield {
                    "type": "error",
                    "message": "Scraping failed",
                }
                return

            yield {
                "type": "step",
                "step": 2,
                "name": "scraping",
                "status": "completed",
                "message": "Content scraping completed",
            }

            # Step 3: Analysis (implicit in scraping)
            yield {
                "type": "step",
                "step": 3,
                "name": "analysis",
                "status": "completed",
                "message": "Content analyzed and categorized",
            }

            # Step 4: Enhancement
            yield {
                "type": "step",
                "step": 4,
                "name": "enhancement",
                "status": "running",
                "message": "Starting AI enhancement...",
            }

            # Create enhancement job
            enhancement_job = EnhancementJob(
                project_id=project_id,
                scraping_job_id=scraping_job.id,
                mode=enhancement_mode,
                status=JobStatus.PENDING,
            )
            self.session.add(enhancement_job)
            await self.session.commit()
            await self.session.refresh(enhancement_job)

            # Execute enhancement
            enhancement_complete = False
            skill_id = None
            async for event in self.enhancer.enhance_content(
                enhancement_job.id, enhancement_mode
            ):
                yield {
                    "type": "enhancement",
                    "step": 4,
                    **event,
                }
                if event.get("type") == "complete":
                    enhancement_complete = True
                    skill_id = event.get("skill_id")

            if not enhancement_complete or not skill_id:
                yield {
                    "type": "error",
                    "message": "Enhancement failed",
                }
                return

            yield {
                "type": "step",
                "step": 4,
                "name": "enhancement",
                "status": "completed",
                "message": "AI enhancement completed",
            }

            # Step 5: Packaging
            yield {
                "type": "step",
                "step": 5,
                "name": "packaging",
                "status": "running",
                "message": f"Creating {target_platform.value} package...",
            }

            # Create package
            package_data = await self.packager.create_package(
                skill_id, target_platform
            )

            yield {
                "type": "step",
                "step": 5,
                "name": "packaging",
                "status": "completed",
                "message": f"Package created ({len(package_data)} bytes)",
            }

            # Final completion
            yield {
                "type": "complete",
                "message": "Workflow completed successfully",
                "skill_id": str(skill_id),
                "package_size": len(package_data),
            }

        except Exception as e:
            yield {
                "type": "error",
                "message": f"Workflow error: {str(e)}",
            }

    async def execute_scraping_step(
        self, project_id: UUID, config_id: UUID
    ) -> AsyncIterator[dict[str, Any]]:
        """Execute only the scraping step."""
        config = await self.session.get(Configuration, config_id)
        if not config:
            yield {"type": "error", "message": "Configuration not found"}
            return

        scraping_job = ScrapingJob(
            project_id=project_id,
            configuration_id=config_id,
            source_type=config.source_type,
            status=JobStatus.PENDING,
        )
        self.session.add(scraping_job)
        await self.session.commit()
        await self.session.refresh(scraping_job)

        async for event in self.scraper.scrape_documentation(
            scraping_job.id, config.config_data
        ):
            yield event

    async def execute_enhancement_step(
        self, scraping_job_id: UUID, mode: EnhancementMode = EnhancementMode.AUTO
    ) -> AsyncIterator[dict[str, Any]]:
        """Execute only the enhancement step."""
        scraping_job = await self.session.get(ScrapingJob, scraping_job_id)
        if not scraping_job:
            yield {"type": "error", "message": "Scraping job not found"}
            return

        enhancement_job = EnhancementJob(
            project_id=scraping_job.project_id,
            scraping_job_id=scraping_job_id,
            mode=mode,
            status=JobStatus.PENDING,
        )
        self.session.add(enhancement_job)
        await self.session.commit()
        await self.session.refresh(enhancement_job)

        async for event in self.enhancer.enhance_content(enhancement_job.id, mode):
            yield event

    async def execute_packaging_step(
        self, skill_id: UUID, target_platform: TargetPlatform = TargetPlatform.CLAUDE
    ) -> bytes:
        """Execute only the packaging step."""
        return await self.packager.create_package(skill_id, target_platform)
