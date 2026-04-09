from sqlalchemy import (
    Column, String, Boolean, Float,
    DateTime, Date, Text, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class CurrentAffair(Base):
    __tablename__ = "current_affairs"

    id                   = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    title                = Column(String, nullable=False)
    source               = Column(String, nullable=False)
    source_url           = Column(String, nullable=False)
    published_date       = Column(Date, nullable=False)
    original_content     = Column(Text)
    summary              = Column(Text, nullable=False)
    upsc_angle           = Column(Text)
    gs_papers            = Column(ARRAY(String))
    subjects             = Column(ARRAY(String))
    key_terms            = Column(ARRAY(String))
    probable_question    = Column(Text)
    upsc_relevance_score = Column(Float)
    is_premium           = Column(Boolean, default=False)
    qdrant_id            = Column(String)
    topic_ids            = Column(ARRAY(UUID(as_uuid=True)))
    tag_ids              = Column(ARRAY(UUID(as_uuid=True)))
    window_years         = Column(ARRAY(String))
    created_at           = Column(DateTime(timezone=True),
                                server_default=func.now())

    links = relationship("CurrentAffairLink",
                        back_populates="current_affair",
                        cascade="all, delete-orphan")

class CurrentAffairLink(Base):
    __tablename__ = "current_affairs_links"

    id                = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    current_affair_id = Column(UUID(as_uuid=True),
                            ForeignKey("current_affairs.id",
                                        ondelete="CASCADE"),
                            nullable=False)
    linked_type       = Column(String)
    linked_id         = Column(String, nullable=False)
    relevance_note    = Column(Text)
    created_at        = Column(DateTime(timezone=True),
                            server_default=func.now())

    current_affair = relationship("CurrentAffair", back_populates="links")