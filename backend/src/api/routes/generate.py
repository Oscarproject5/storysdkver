"""
Novel generation routes using NovelForge SDK.
"""

import asyncio
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sse_starlette.sse import EventSourceResponse
from novelforge import NovelForgeClient, NovelForgeOptions, StyleConfig, RubricConfig
from api.database import get_db
from api.models import User, Project, Artifact, Event, ProjectStatus
from api.schemas import (
    GenerateConceptRequest,
    GenerateWorldcastRequest,
    GeneratePlotRequest,
    GenerateScenesRequest,
    GenerateNovelRequest,
    ArtifactResponse,
    SSEMessage,
)
from api.auth import get_current_active_user
from api.config import settings

router = APIRouter(prefix="/generate", tags=["generation"])


async def get_project(
    project_id: str,
    user_id: int,
    db: AsyncSession,
) -> Project:
    """Helper to get project and verify ownership."""
    result = await db.execute(
        select(Project).where(
            Project.project_id == project_id,
            Project.user_id == user_id,
        )
    )

    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    return project


async def create_novelforge_client(project: Project) -> NovelForgeClient:
    """Create NovelForge SDK client for a project."""
    # Parse style config
    style_config = None
    if project.style_config:
        style_config = StyleConfig(**project.style_config)

    # Parse rubric config
    rubric_config = None
    if project.rubric_config:
        rubric_config = RubricConfig(**project.rubric_config)

    # Create options
    options = NovelForgeOptions(
        job_id=project.project_id,
        style=style_config,
        rubric=rubric_config,
        api_key=settings.anthropic_api_key,
        artifacts_dir=settings.artifacts_dir,
        save_intermediate=True,
    )

    return NovelForgeClient(options=options)


async def save_artifact_to_db(
    db: AsyncSession,
    project: Project,
    key: str,
    content: dict | str,
    artifact_type: str,
    word_count: int | None = None,
) -> Artifact:
    """Save artifact to database."""
    artifact = Artifact(
        project_id=project.id,
        key=key,
        artifact_type=artifact_type,
        content=content,
        word_count=word_count,
    )

    db.add(artifact)
    await db.commit()
    await db.refresh(artifact)

    return artifact


async def save_event_to_db(
    db: AsyncSession,
    project: Project,
    event_type: str,
    message: str,
    progress: float | None = None,
    metadata: dict | None = None,
):
    """Save progress event to database."""
    event = Event(
        project_id=project.id,
        event_type=event_type,
        message=message,
        progress=progress,
        metadata=metadata,
    )

    db.add(event)
    await db.commit()


@router.post("/concept", response_model=ArtifactResponse)
async def generate_concept(
    request: GenerateConceptRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Generate story concept.

    Args:
        request: Concept generation request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Generated concept artifact
    """
    project = await get_project(request.project_id, current_user.id, db)

    # Update project status
    project.status = ProjectStatus.GENERATING
    await db.commit()

    try:
        # Create SDK client
        client = await create_novelforge_client(project)

        # Generate concept
        result = await client.generate_concept(
            user_prompt=request.user_prompt,
            project_id=project.project_id,
        )

        # Save artifact
        artifact = await save_artifact_to_db(
            db=db,
            project=project,
            key="concept",
            content=result["concept"],
            artifact_type="json",
        )

        # Update project
        if "title" in result["concept"]:
            project.title = result["concept"]["tagline"]

        project.status = ProjectStatus.DRAFT
        await db.commit()

        return artifact

    except Exception as e:
        project.status = ProjectStatus.FAILED
        project.error_message = str(e)
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Concept generation failed: {str(e)}",
        )


@router.post("/worldcast", response_model=ArtifactResponse)
async def generate_worldcast(
    request: GenerateWorldcastRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Generate story bible (worldcast).

    Args:
        request: Worldcast generation request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Generated worldcast artifact
    """
    project = await get_project(request.project_id, current_user.id, db)

    # Get concept artifact
    concept_result = await db.execute(
        select(Artifact).where(
            Artifact.project_id == project.id,
            Artifact.key == "concept",
        )
    )
    concept_artifact = concept_result.scalar_one_or_none()

    if not concept_artifact:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Concept must be generated first",
        )

    # Update project status
    project.status = ProjectStatus.GENERATING
    await db.commit()

    try:
        # Create SDK client
        client = await create_novelforge_client(project)

        # Generate worldcast
        result = await client.generate_worldcast(
            concept=concept_artifact.content,
            project_id=project.project_id,
        )

        # Save artifact
        artifact = await save_artifact_to_db(
            db=db,
            project=project,
            key="worldcast",
            content=result["worldcast"],
            artifact_type="json",
        )

        project.status = ProjectStatus.DRAFT
        await db.commit()

        return artifact

    except Exception as e:
        project.status = ProjectStatus.FAILED
        project.error_message = str(e)
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Worldcast generation failed: {str(e)}",
        )


@router.get("/stream/{project_id}")
async def stream_generation_progress(
    project_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Stream real-time generation progress using Server-Sent Events.

    Args:
        project_id: Project ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        SSE event stream
    """
    project = await get_project(project_id, current_user.id, db)

    async def event_generator():
        """Generate SSE events from database."""
        last_event_id = 0

        while True:
            # Fetch new events
            result = await db.execute(
                select(Event)
                .where(
                    Event.project_id == project.id,
                    Event.id > last_event_id,
                )
                .order_by(Event.id)
            )

            events = result.scalars().all()

            for event in events:
                # Create SSE message
                sse_message = SSEMessage(
                    type=event.event_type,
                    data={
                        "message": event.message,
                        "progress": event.progress,
                        "metadata": event.metadata,
                        "timestamp": event.timestamp.isoformat(),
                    },
                )

                yield sse_message.to_sse()
                last_event_id = event.id

            # Refresh project to check status
            await db.refresh(project)

            # Exit if generation is complete or failed
            if project.status in [ProjectStatus.COMPLETED, ProjectStatus.FAILED]:
                break

            # Wait before polling again
            await asyncio.sleep(0.5)

    return EventSourceResponse(event_generator())


@router.post("/novel")
async def generate_complete_novel(
    request: GenerateNovelRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Start generation of a complete novel (background job).

    This endpoint starts the generation process and returns immediately.
    Use the /stream/{project_id} endpoint to monitor progress.

    Args:
        request: Novel generation request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Success message with project status
    """
    project = await get_project(request.project_id, current_user.id, db)

    # Update project status
    project.status = ProjectStatus.GENERATING
    project.started_at = datetime.utcnow()
    await db.commit()

    # TODO: Queue background job with Dramatiq
    # For now, return success message
    # In Phase 3B, we'll implement actual background processing

    return {
        "message": "Novel generation started",
        "project_id": project.project_id,
        "status": project.status,
        "stream_url": f"/api/v1/generate/stream/{project.project_id}",
    }
