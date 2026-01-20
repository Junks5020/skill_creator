"""AI enhancement service using the integrated AI model."""

import json
from typing import Any, AsyncIterator
from uuid import UUID

from langchain.messages import HumanMessage
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.langchain_tools_demo import build_agent, build_model
from app.models.db_models import (
    EnhancementJob,
    EnhancementMode,
    JobStatus,
    ScrapedContent,
    Skill,
    SkillFile,
    TargetPlatform,
)


class EnhancementService:
    """Service for AI enhancement of scraped content."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def enhance_content(
        self, job_id: UUID, mode: EnhancementMode
    ) -> AsyncIterator[dict[str, Any]]:
        """Enhance scraped content with AI."""
        # Get enhancement job
        job = await self.session.get(EnhancementJob, job_id)
        if not job:
            yield {"type": "error", "message": "Enhancement job not found"}
            return

        # Update job status
        job.status = JobStatus.RUNNING
        await self.session.commit()

        try:
            # Get scraped content
            result = await self.session.execute(
                select(ScrapedContent).where(
                    ScrapedContent.job_id == job.scraping_job_id
                )
            )
            contents = result.scalars().all()

            if not contents:
                yield {"type": "error", "message": "No scraped content found"}
                return

            yield {
                "type": "progress",
                "message": f"Found {len(contents)} pages to enhance",
                "progress": 10,
            }

            # Combine all content
            combined_content = "\n\n".join(
                [f"# {c.title}\n\n{c.content}" for c in contents]
            )

            # Prepare enhancement prompt
            prompt = self._build_enhancement_prompt(combined_content, mode)

            yield {
                "type": "progress",
                "message": "Starting AI enhancement...",
                "progress": 20,
            }

            # Stream AI enhancement
            if mode == EnhancementMode.NONE:
                # No enhancement, just format
                enhanced_content = self._format_skill_content(combined_content)
                yield {"type": "ai_chunk", "content": enhanced_content}
                yield {"type": "progress", "message": "Formatting complete", "progress": 100}
            else:
                # Use AI model for enhancement
                model = build_model()
                enhanced_content = ""

                async for chunk in model.astream([HumanMessage(content=prompt)]):
                    content = getattr(chunk, "content", "")
                    if content:
                        enhanced_content += content
                        yield {"type": "ai_chunk", "content": content}

                yield {
                    "type": "progress",
                    "message": "AI enhancement complete",
                    "progress": 80,
                }

            # Create skill
            skill = Skill(
                project_id=job.project_id,
                enhancement_job_id=job_id,
                name=f"Skill for Project {job.project_id}",
                description="AI-enhanced skill from scraped content",
                skill_content=enhanced_content,
                target_platform=TargetPlatform.CLAUDE,
                metadata={
                    "enhancement_mode": mode.value,
                    "content_count": len(contents),
                    "total_words": sum(len(c.content.split()) for c in contents),
                },
            )
            self.session.add(skill)
            await self.session.flush()

            # Create skill files
            skill_md = SkillFile(
                skill_id=skill.id,
                file_path="SKILL.md",
                content=enhanced_content,
                file_type="markdown",
            )
            self.session.add(skill_md)

            # Create skill.yaml
            skill_yaml = self._generate_skill_yaml(skill, contents)
            skill_yaml_file = SkillFile(
                skill_id=skill.id,
                file_path="skill.yaml",
                content=skill_yaml,
                file_type="yaml",
            )
            self.session.add(skill_yaml_file)

            await self.session.commit()

            yield {
                "type": "progress",
                "message": "Skill created successfully",
                "progress": 100,
            }

            # Update job status
            job.status = JobStatus.COMPLETED
            job.progress = 100
            await self.session.commit()

            yield {"type": "done", "status": "completed", "skill_id": str(skill.id)}

        except Exception as e:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            await self.session.commit()
            yield {"type": "error", "message": str(e)}

    def _build_enhancement_prompt(self, content: str, mode: EnhancementMode) -> str:
        """Build enhancement prompt based on mode."""
        base_prompt = f"""You are an expert at creating Claude AI skills.

Your task is to analyze and enhance the following content to create a comprehensive, well-structured skill document.

Content to enhance:
{content[:10000]}  # Limit to first 10000 chars for demo

Please:
1. Organize the content into clear sections
2. Extract key concepts and APIs
3. Add usage examples where appropriate
4. Create a clear structure with headers
5. Ensure the content is actionable for Claude AI

Generate a well-formatted markdown document that can be used as a Claude AI skill."""

        if mode == EnhancementMode.AUTO:
            return base_prompt + "\n\nUse your best judgment to enhance this content."
        elif mode == EnhancementMode.API:
            return base_prompt + "\n\nFocus on API documentation and technical details."
        elif mode == EnhancementMode.LOCAL:
            return base_prompt + "\n\nProvide a concise, locally-optimized enhancement."
        else:
            return base_prompt

    def _format_skill_content(self, content: str) -> str:
        """Format content without AI enhancement."""
        return f"""# Skill Documentation

## Overview

This skill was created from scraped content.

## Content

{content}

## Usage

Use this skill to get information about the topics covered above.
"""

    def _generate_skill_yaml(self, skill: Skill, contents: list[ScrapedContent]) -> str:
        """Generate skill.yaml file."""
        yaml_content = f"""name: {skill.name}
description: {skill.description or 'AI-enhanced skill'}
version: 1.0.0
platform: {skill.target_platform.value}

metadata:
  created_at: {skill.created_at.isoformat()}
  content_sources: {len(contents)}
  enhancement_mode: {skill.metadata.get('enhancement_mode', 'none')}

sources:
"""
        for content in contents[:10]:  # Limit to first 10 sources
            yaml_content += f"""  - title: {content.title}
    url: {content.url}
    category: {content.category or 'general'}
"""

        return yaml_content


async def execute_enhancement_job(job_id: UUID) -> AsyncIterator[dict[str, Any]]:
    """Execute an enhancement job."""
    from app.core.database import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        try:
            # Get job
            job = await session.get(EnhancementJob, job_id)
            if not job:
                yield {"type": "error", "message": "Job not found"}
                return

            # Create enhancement service
            enhancer = EnhancementService(session)

            # Execute enhancement
            async for event in enhancer.enhance_content(job_id, job.enhancement_mode):
                yield event

        except Exception as e:
            yield {"type": "error", "message": str(e)}
