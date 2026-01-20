"""Skill packaging service for creating deployable skill packages."""

import io
import json
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import UUID

import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import (
    Skill,
    SkillFile,
    SkillPackage,
    TargetPlatform,
)


class PackagerService:
    """Service for packaging skills for different platforms."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_package(
        self, skill_id: UUID, target_platform: TargetPlatform = TargetPlatform.CLAUDE
    ) -> bytes:
        """Create a skill package for the specified platform."""
        # Get skill and files
        skill = await self.session.get(Skill, skill_id)
        if not skill:
            raise ValueError("Skill not found")

        result = await self.session.execute(
            select(SkillFile).where(SkillFile.skill_id == skill_id)
        )
        files = result.scalars().all()

        # Create package based on platform
        if target_platform == TargetPlatform.CLAUDE:
            package_data = await self._create_claude_package(skill, files)
        elif target_platform == TargetPlatform.GEMINI:
            package_data = await self._create_gemini_package(skill, files)
        elif target_platform == TargetPlatform.OPENAI:
            package_data = await self._create_openai_package(skill, files)
        else:
            package_data = await self._create_markdown_package(skill, files)

        # Save package record
        package = SkillPackage(
            skill_id=skill_id,
            target_platform=target_platform,
            file_size=len(package_data),
            package_data=package_data,
        )
        self.session.add(package)
        await self.session.commit()

        return package_data

    async def _create_claude_package(
        self, skill: Skill, files: list[SkillFile]
    ) -> bytes:
        """Create Claude AI skill package (ZIP + skill.yaml)."""
        buffer = io.BytesIO()

        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            # Create skill.yaml
            skill_yaml = {
                "name": skill.name,
                "description": skill.description,
                "version": "1.0.0",
                "created_at": datetime.utcnow().isoformat(),
                "files": [],
            }

            # Add all files
            for file in files:
                file_path = file.file_path
                zf.writestr(file_path, file.content)
                skill_yaml["files"].append(
                    {
                        "path": file_path,
                        "type": file.file_type,
                        "size": len(file.content),
                    }
                )

            # Add skill.yaml
            zf.writestr("skill.yaml", yaml.dump(skill_yaml, sort_keys=False))

            # Add SKILL.md (main documentation)
            skill_md = self._generate_skill_md(skill, files)
            zf.writestr("SKILL.md", skill_md)

        buffer.seek(0)
        return buffer.read()

    async def _create_gemini_package(
        self, skill: Skill, files: list[SkillFile]
    ) -> bytes:
        """Create Google Gemini skill package (tar.gz format)."""
        import tarfile

        buffer = io.BytesIO()

        with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
            # Add metadata
            metadata = {
                "name": skill.name,
                "description": skill.description,
                "version": "1.0.0",
                "platform": "gemini",
            }
            metadata_bytes = json.dumps(metadata, indent=2).encode("utf-8")
            info = tarfile.TarInfo(name="metadata.json")
            info.size = len(metadata_bytes)
            tar.addfile(info, io.BytesIO(metadata_bytes))

            # Add all files
            for file in files:
                content_bytes = file.content.encode("utf-8")
                info = tarfile.TarInfo(name=file.file_path)
                info.size = len(content_bytes)
                tar.addfile(info, io.BytesIO(content_bytes))

        buffer.seek(0)
        return buffer.read()

    async def _create_openai_package(
        self, skill: Skill, files: list[SkillFile]
    ) -> bytes:
        """Create OpenAI ChatGPT skill package (ZIP + vector store format)."""
        buffer = io.BytesIO()

        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            # Create manifest
            manifest = {
                "name": skill.name,
                "description": skill.description,
                "version": "1.0.0",
                "platform": "openai",
                "vector_store": True,
            }
            zf.writestr("manifest.json", json.dumps(manifest, indent=2))

            # Add all files in documents/ directory
            for file in files:
                zf.writestr(f"documents/{file.file_path}", file.content)

        buffer.seek(0)
        return buffer.read()

    async def _create_markdown_package(
        self, skill: Skill, files: list[SkillFile]
    ) -> bytes:
        """Create generic Markdown skill package."""
        buffer = io.BytesIO()

        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            # Create README
            readme = f"""# {skill.name}

{skill.description}

## Files

"""
            for file in files:
                readme += f"- `{file.file_path}` ({file.file_type})\n"

            zf.writestr("README.md", readme)

            # Add all files
            for file in files:
                zf.writestr(file.file_path, file.content)

        buffer.seek(0)
        return buffer.read()

    def _generate_skill_md(self, skill: Skill, files: list[SkillFile]) -> str:
        """Generate SKILL.md content."""
        content = f"""# {skill.name}

{skill.description}

## Overview

This skill package contains comprehensive knowledge about {skill.name}.

## Contents

"""
        # Group files by category
        categories: dict[str, list[SkillFile]] = {}
        for file in files:
            category = file.file_type or "general"
            if category not in categories:
                categories[category] = []
            categories[category].append(file)

        # Add file listings by category
        for category, category_files in sorted(categories.items()):
            content += f"\n### {category.title()}\n\n"
            for file in sorted(category_files, key=lambda f: f.file_path):
                content += f"- `{file.file_path}`\n"

        content += f"""

## Usage

This skill can be used to:
- Understand {skill.name} concepts and APIs
- Get code examples and best practices
- Reference documentation and guides

## Metadata

- **Created**: {datetime.utcnow().strftime('%Y-%m-%d')}
- **Files**: {len(files)}
- **Platform**: Claude AI

"""
        return content

    async def get_package(self, package_id: UUID) -> bytes | None:
        """Get package data by ID."""
        package = await self.session.get(SkillPackage, package_id)
        if not package:
            return None
        return package.package_data

    async def list_packages(self, skill_id: UUID) -> list[SkillPackage]:
        """List all packages for a skill."""
        result = await self.session.execute(
            select(SkillPackage).where(SkillPackage.skill_id == skill_id)
        )
        return list(result.scalars().all())
