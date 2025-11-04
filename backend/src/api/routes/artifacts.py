"""
Artifact retrieval routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from api.database import get_db
from api.models import User, Project, Artifact
from api.schemas import ArtifactResponse
from api.auth import get_current_active_user

router = APIRouter(prefix="/artifacts", tags=["artifacts"])


@router.get("/{project_id}", response_model=list[ArtifactResponse])
async def list_artifacts(
    project_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List all artifacts for a project.

    Args:
        project_id: Project ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        List of artifacts

    Raises:
        HTTPException: If project not found or unauthorized
    """
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.project_id == project_id,
            Project.user_id == current_user.id,
        )
    )

    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    # Get all artifacts
    result = await db.execute(
        select(Artifact)
        .where(Artifact.project_id == project.id)
        .order_by(Artifact.created_at.desc())
    )

    artifacts = result.scalars().all()
    return artifacts


@router.get("/{project_id}/{key}", response_model=ArtifactResponse)
async def get_artifact(
    project_id: str,
    key: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific artifact by key.

    Args:
        project_id: Project ID
        key: Artifact key
        current_user: Current authenticated user
        db: Database session

    Returns:
        Artifact object

    Raises:
        HTTPException: If project or artifact not found or unauthorized
    """
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.project_id == project_id,
            Project.user_id == current_user.id,
        )
    )

    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    # Get artifact
    result = await db.execute(
        select(Artifact).where(
            Artifact.project_id == project.id,
            Artifact.key == key,
        )
    )

    artifact = result.scalar_one_or_none()

    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found",
        )

    return artifact


@router.get("/{project_id}/{key}/raw")
async def get_artifact_raw(
    project_id: str,
    key: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get raw artifact content (JSON or Markdown).

    Args:
        project_id: Project ID
        key: Artifact key
        current_user: Current authenticated user
        db: Database session

    Returns:
        Raw artifact content with appropriate content type

    Raises:
        HTTPException: If project or artifact not found or unauthorized
    """
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.project_id == project_id,
            Project.user_id == current_user.id,
        )
    )

    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    # Get artifact
    result = await db.execute(
        select(Artifact).where(
            Artifact.project_id == project.id,
            Artifact.key == key,
        )
    )

    artifact = result.scalar_one_or_none()

    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found",
        )

    # Determine content type and format response
    if artifact.artifact_type == "json":
        import json

        return Response(
            content=json.dumps(artifact.content, indent=2),
            media_type="application/json",
        )
    else:  # markdown
        return Response(
            content=str(artifact.content),
            media_type="text/markdown",
        )
