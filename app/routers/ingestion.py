from datetime import datetime
from pathlib import Path
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.content import StudyMaterial
from app.models.system import IngestionJob
from app.schemas.ingestion import (
    IngestionJobResponse,
    ProcessMaterialResponse,
    StudyMaterialDetailResponse,
    StudyMaterialResponse,
    UploadMaterialResponse,
)
from app.services.ingestion import IngestionPipeline
from app.services.storage import R2StorageClient

router = APIRouter()


def infer_collection_name(material_type: str) -> str:
    mapping = {
        "optional": "optional_subjects",
        "current_affairs": "current_affairs",
        "pyq_prelims": "pyq_prelims",
        "pyq_mains": "pyq_mains",
    }
    return mapping.get(material_type, "study_material")


async def get_material_or_404(material_id: UUID, db: AsyncSession) -> StudyMaterial:
    result = await db.execute(
        select(StudyMaterial).where(StudyMaterial.id == material_id)
    )
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Study material not found: {material_id}",
        )
    return material


async def get_latest_job(material_id: UUID, db: AsyncSession) -> Optional[IngestionJob]:
    result = await db.execute(
        select(IngestionJob)
        .where(IngestionJob.material_id == material_id)
        .order_by(IngestionJob.created_at.desc())
    )
    return result.scalars().first()


@router.post(
    "/materials/upload",
    response_model=UploadMaterialResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a PDF to R2 and register it as study material",
)
async def upload_material(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    subject: str = Form(...),
    material_type: str = Form("ncert"),
    class_level: Optional[str] = Form(None),
    author: Optional[str] = Form(None),
    edition: Optional[str] = Form(None),
    total_pages: Optional[int] = Form(None),
    total_chapters: Optional[int] = Form(None),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A PDF filename is required",
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported",
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded PDF is empty",
        )

    storage = R2StorageClient()
    object_key = storage.upload_pdf(
        file_bytes=file_bytes,
        file_name=file.filename,
        folder="study-materials",
    )

    material = StudyMaterial(
        title=title or Path(file.filename).stem,
        type=material_type,
        subject=subject,
        class_level=class_level,
        author=author,
        edition=edition,
        total_pages=total_pages,
        total_chapters=total_chapters,
        r2_path=object_key,
        r2_bucket=storage.bucket_name,
        file_size_mb=round(len(file_bytes) / (1024 * 1024), 2),
        processing_status="pending",
        qdrant_collection=infer_collection_name(material_type),
    )
    db.add(material)
    await db.flush()

    job = IngestionJob(
        material_id=material.id,
        job_type="pdf_ingestion",
        status="pending",
    )
    db.add(job)

    await db.commit()
    await db.refresh(material)
    await db.refresh(job)

    return UploadMaterialResponse(
        material=StudyMaterialResponse.model_validate(material),
        ingestion_job=IngestionJobResponse.model_validate(job),
    )


@router.post(
    "/materials/{material_id}/process",
    response_model=ProcessMaterialResponse,
    summary="Parse a registered PDF and store its chunks in Qdrant",
)
async def process_material(
    material_id: UUID,
    collection_name: Optional[str] = Query(
        None,
        description="Override the target Qdrant collection for this run",
    ),
    db: AsyncSession = Depends(get_db),
):
    material = await get_material_or_404(material_id, db)
    job = await get_latest_job(material.id, db)

    if job is None:
        job = IngestionJob(
            material_id=material.id,
            job_type="pdf_ingestion",
            status="pending",
        )
        db.add(job)
        await db.flush()

    now = datetime.utcnow()
    target_collection = (
        collection_name
        or material.qdrant_collection
        or infer_collection_name(material.type)
    )

    material.processing_status = "processing"
    material.processing_error = None
    material.qdrant_collection = target_collection
    job.status = "processing"
    job.started_at = now
    job.completed_at = None
    job.error_log = None

    await db.commit()

    pipeline = IngestionPipeline()

    try:
        result = await pipeline.process_pdf(
            r2_object_key=material.r2_path,
            collection_name=target_collection,
            metadata={
                "material_id": str(material.id),
                "title": material.title,
                "subject": material.subject,
                "material_type": material.type,
            },
        )
    except Exception as exc:
        material.processing_status = "failed"
        material.processing_error = str(exc)
        job.status = "failed"
        job.completed_at = datetime.utcnow()
        job.error_log = str(exc)
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingestion failed: {exc}",
        ) from exc

    material.total_chunks = result["chunks_created"]
    material.processing_status = "completed"
    material.processing_error = None
    material.processed_at = datetime.utcnow()
    material.qdrant_collection = result["collection"]

    job.status = "completed"
    job.completed_at = datetime.utcnow()
    job.total_items = result["chunks_created"]
    job.processed_items = result["vectors_stored"]

    await db.commit()
    await db.refresh(material)
    await db.refresh(job)

    return ProcessMaterialResponse(
        material=StudyMaterialResponse.model_validate(material),
        ingestion_job=IngestionJobResponse.model_validate(job),
        chunks_created=result["chunks_created"],
        vectors_stored=result["vectors_stored"],
        collection=result["collection"],
        source=result["source"],
    )


@router.get(
    "/materials",
    response_model=list[StudyMaterialResponse],
    summary="List all uploaded study materials",
)
async def list_materials(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(StudyMaterial).order_by(StudyMaterial.created_at.desc())
    )
    materials = result.scalars().all()
    return [StudyMaterialResponse.model_validate(material) for material in materials]


@router.get(
    "/materials/{material_id}",
    response_model=StudyMaterialDetailResponse,
    summary="Get a study material with its latest ingestion job",
)
async def get_material_detail(material_id: UUID, db: AsyncSession = Depends(get_db)):
    material = await get_material_or_404(material_id, db)
    latest_job = await get_latest_job(material.id, db)

    response_data = StudyMaterialResponse.model_validate(material).model_dump()
    response_data["latest_job"] = (
        IngestionJobResponse.model_validate(latest_job) if latest_job else None
    )
    return StudyMaterialDetailResponse(**response_data)


@router.get(
    "/jobs/{job_id}",
    response_model=IngestionJobResponse,
    summary="Get a single ingestion job by id",
)
async def get_job_detail(job_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(IngestionJob).where(IngestionJob.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ingestion job not found: {job_id}",
        )
    return IngestionJobResponse.model_validate(job)
