from sqlalchemy import (
    Column, String, Boolean, Integer,
    Numeric, Float, DateTime, Text, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class IngestionJob(Base):
    __tablename__ = "ingestion_jobs"

    id              = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    material_id     = Column(UUID(as_uuid=True),
                            ForeignKey("study_materials.id"))
    job_type        = Column(String, nullable=False)
    status          = Column(String, default="pending")
    started_at      = Column(DateTime(timezone=True))
    completed_at    = Column(DateTime(timezone=True))
    total_items     = Column(Integer, default=0)
    processed_items = Column(Integer, default=0)
    error_log       = Column(Text)
    created_at      = Column(DateTime(timezone=True),
                            server_default=func.now())

    material = relationship("StudyMaterial",
                            back_populates="ingestion_jobs")

class APICostLog(Base):
    __tablename__ = "api_cost_log"

    id                 = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    model              = Column(String, nullable=False)
    feature            = Column(String, nullable=False)
    input_tokens       = Column(Integer)
    output_tokens      = Column(Integer)
    estimated_cost_usd = Column(Numeric(10, 6))
    user_id            = Column(UUID(as_uuid=True),
                                ForeignKey("users.id"))
    cache_hit          = Column(Boolean, default=False)
    created_at         = Column(DateTime(timezone=True),
                                server_default=func.now())

class QueryCache(Base):
    __tablename__ = "query_cache"

    id              = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    query_hash      = Column(String, unique=True, nullable=False)
    query_text      = Column(Text, nullable=False)
    response        = Column(Text, nullable=False)
    model_used      = Column(String, nullable=False)
    subject_filter  = Column(String)
    collection_used = Column(String)
    hits            = Column(Integer, default=0)
    created_at      = Column(DateTime(timezone=True),
                            server_default=func.now())
    last_hit        = Column(DateTime(timezone=True),
                            server_default=func.now())
    expires_at      = Column(DateTime(timezone=True),
                            server_default=text(
                                "NOW() + INTERVAL '7 days'"))

class SemanticCacheLog(Base):
    __tablename__ = "semantic_cache_log"

    id             = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    query_text     = Column(Text, nullable=False)
    matched_query  = Column(Text)
    similarity     = Column(Float)
    cache_hit      = Column(Boolean, nullable=False)
    feature        = Column(String)
    subject_filter = Column(String)
    model_saved    = Column(String)
    cost_saved_usd = Column(Numeric(10, 6))
    created_at     = Column(DateTime(timezone=True),
                            server_default=func.now())