"""API routes for skill packaging."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.db_models import TargetPlatform
from app.services.packager import PackagerService

router = APIRouter()


@router.post("/skills/{skill_id}/package")
async def create_package(
    skill_id: UUID,
    target_platform: TargetPlatform = TargetPlatform.CLAUDE,
    db: AsyncSession = Depends(get_db),
):
    """Create a skill package for the specified platform.

    Args:
        skill_id: Skill UUID
        target_platform: Target platform (claude, gemini, openai, markdown)

    Returns:
        Package metadata
    """
    try:
        packager = PackagerService(db)
        package_data = await packager.create_package(skill_id, target_platform)

        return {
            "message": "Package created successfully",
            "skill_id": str(skill_id),
            "target_platform": target_platform.value,
            "size": len(package_data),
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create package: {e}")


@router.get("/skills/{skill_id}/packages")
async def list_packages(
    skill_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """List all packages for a skill.

    Args:
        skill_id: Skill UUID

    Returns:
        List of packages
    """
    packager = PackagerService(db)
    packages = await packager.list_packages(skill_id)

    return {
        "skill_id": str(skill_id),
        "packages": [
            {
                "id": str(pkg.id),
                "target_platform": pkg.target_platform.value,
                "file_size": pkg.file_size,
                "created_at": pkg.created_at.isoformat(),
            }
            for pkg in packages
        ],
    }


@router.get("/packages/{package_id}/download")
async def download_package(
    package_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Download a skill package.

    Args:
        package_id: Package UUID

    Returns:
        Package file as download
    """
    packager = PackagerService(db)
    package_data = await packager.get_package(package_id)

    if not package_data:
        raise HTTPException(status_code=404, detail="Package not found")

    # Get package info for filename
    from app.models.db_models import Skill, SkillPackage

    package = await db.get(SkillPackage, package_id)
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")

    # Determine file extension based on platform
    ext_map = {
        TargetPlatform.CLAUDE: "zip",
        TargetPlatform.GEMINI: "tar.gz",
        TargetPlatform.OPENAI: "zip",
        TargetPlatform.MARKDOWN: "zip",
    }
    ext = ext_map.get(package.target_platform, "zip")

    # Get skill name for filename
    skill = await db.get(Skill, package.skill_id)
    filename = f"{skill.name if skill else 'skill'}_{package.target_platform.value}.{ext}"

    return StreamingResponse(
        iter([package_data]),
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Length": str(len(package_data)),
        },
    )
