from sqlalchemy import (
    Column, String, Boolean, Integer,
    Float, DateTime, Text, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class StudyMaterial(Base):
    __tablename__ = "study_materials"

    id                = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    title             = Column(String, nullable=False)
    type              = Column(String, nullable=False)
    subject           = Column(String, nullable=False)
    class_level       = Column(String)
    author            = Column(String)
    edition           = Column(String)
    total_pages       = Column(Integer)
    total_chapters    = Column(Integer)
    total_chunks      = Column(Integer, default=0)
    r2_path           = Column(String, nullable=False)
    r2_bucket         = Column(String, default="trijyothi-pdfs")
    file_size_mb      = Column(Float)
    processing_status = Column(String, default="pending")
    processing_error  = Column(Text)
    processed_at      = Column(DateTime(timezone=True))
    qdrant_collection = Column(String)
    created_at        = Column(DateTime(timezone=True),
                            server_default=func.now())
    updated_at        = Column(DateTime(timezone=True),
                            server_default=func.now(),
                            onupdate=func.now())

    ingestion_jobs = relationship("IngestionJob",
                                back_populates="material")

class Syllabus(Base):
    __tablename__ = "syllabus"

    id                 = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    exam_type          = Column(String, nullable=False)
    paper              = Column(String, index=True)
    subject            = Column(String, index=True)
    optional_name      = Column(String)
    topic              = Column(String, nullable=False)
    subtopic           = Column(String)
    parent_id          = Column(UUID(as_uuid=True),
                                ForeignKey("syllabus.id"))
    display_order      = Column(Integer, default=0)
    upsc_official_text = Column(Text)
    is_high_weightage  = Column(Boolean, default=False)
    created_at         = Column(DateTime(timezone=True),
                                server_default=func.now())

    parent   = relationship("Syllabus", remote_side="Syllabus.id")
    children = relationship("Syllabus")