from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class IngestionJobResponse(BaseModel):
    id: UUID
    material_id: Optional[UUID] = None
    job_type: str
    status: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    total_items: int = 0
    processed_items: int = 0
    error_log: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class StudyMaterialResponse(BaseModel):
    id: UUID
    title: str
    type: str
    subject: str
    class_level: Optional[str] = None
    author: Optional[str] = None
    edition: Optional[str] = None
    total_pages: Optional[int] = None
    total_chapters: Optional[int] = None
    total_chunks: int = 0
    r2_path: str
    r2_bucket: Optional[str] = None
    file_size_mb: Optional[float] = None
    processing_status: str
    processing_error: Optional[str] = None
    processed_at: Optional[datetime] = None
    qdrant_collection: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StudyMaterialDetailResponse(StudyMaterialResponse):
    latest_job: Optional[IngestionJobResponse] = None


class UploadMaterialResponse(BaseModel):
    material: StudyMaterialResponse
    ingestion_job: IngestionJobResponse


class ProcessMaterialResponse(BaseModel):
    material: StudyMaterialResponse
    ingestion_job: IngestionJobResponse
    chunks_created: int
    vectors_stored: int
    collection: str
    source: str
