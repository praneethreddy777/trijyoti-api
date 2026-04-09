from sqlalchemy import (
    Column, String, Boolean, Integer,
    Float, DateTime, Date, Text,
    ForeignKey, UniqueConstraint, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class TopicHierarchy(Base):
    __tablename__ = "topic_hierarchy"

    id                = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    subject           = Column(String, nullable=False)
    topic             = Column(String, nullable=False)
    subtopic          = Column(String)
    parent_id         = Column(UUID(as_uuid=True),
                            ForeignKey("topic_hierarchy.id"))
    level             = Column(Integer, nullable=False)
    display_name      = Column(String, nullable=False)
    display_order     = Column(Integer, default=0)
    exam_relevance    = Column(ARRAY(String))
    gs_papers         = Column(ARRAY(String))
    is_high_weightage = Column(Boolean, default=False)
    upsc_description  = Column(Text)
    created_at        = Column(DateTime(timezone=True),
                            server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "subject", "topic", "subtopic",
            name="uq_topic_hierarchy_subject_topic_subtopic"
        ),
    )

    parent   = relationship("TopicHierarchy",
                            remote_side="TopicHierarchy.id")
    children = relationship("TopicHierarchy")
    tags     = relationship("TopicTag",
                            back_populates="topic",
                            cascade="all, delete-orphan")
    ca_links = relationship("TopicCurrentAffairsLink",
                            back_populates="topic",
                            cascade="all, delete-orphan")
    concept_cache = relationship("ConceptChatCache",
                                back_populates="topic",
                                cascade="all, delete-orphan")

class Tag(Base):
    __tablename__ = "tags"

    id              = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    name            = Column(String, unique=True, nullable=False)
    category        = Column(String, nullable=False)
    display_name    = Column(String)
    parent_tag_id   = Column(UUID(as_uuid=True), ForeignKey("tags.id"))
    upsc_importance = Column(Integer, default=5)
    created_at      = Column(DateTime(timezone=True),
                            server_default=func.now())

    parent_tag = relationship("Tag", remote_side="Tag.id")

class TopicTag(Base):
    __tablename__ = "topic_tags"

    topic_id   = Column(UUID(as_uuid=True),
                        ForeignKey("topic_hierarchy.id", ondelete="CASCADE"),
                        primary_key=True)
    tag_id     = Column(UUID(as_uuid=True),
                        ForeignKey("tags.id", ondelete="CASCADE"),
                        primary_key=True)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True),
                        server_default=func.now())

    topic = relationship("TopicHierarchy", back_populates="tags")
    tag   = relationship("Tag")

class ContentTag(Base):
    __tablename__ = "content_tags"

    id           = Column(UUID(as_uuid=True), primary_key=True,
                        server_default=text("uuid_generate_v4()"))
    content_type = Column(String, nullable=False)
    content_id   = Column(String, nullable=False)
    tag_id       = Column(UUID(as_uuid=True),
                        ForeignKey("tags.id"),
                        nullable=False)
    confidence   = Column(Float, default=1.0)
    tagged_by    = Column(String, default="manual")
    created_at   = Column(DateTime(timezone=True),
                        server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "content_type", "content_id", "tag_id",
            name="uq_content_tags_type_id_tag"
        ),
    )

    tag = relationship("Tag")

class ExamWindow(Base):
    __tablename__ = "exam_windows"

    id           = Column(UUID(as_uuid=True), primary_key=True,
                        server_default=text("uuid_generate_v4()"))
    attempt_year = Column(Integer, unique=True, nullable=False)
    prelims_date = Column(Date, nullable=False)
    window_start = Column(Date, nullable=False)
    window_end   = Column(Date, nullable=False)
    is_active    = Column(Boolean, default=True)
    created_at   = Column(DateTime(timezone=True),
                        server_default=func.now())

class TopicCurrentAffairsLink(Base):
    __tablename__ = "topic_current_affairs_links"

    id                    = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    topic_id              = Column(UUID(as_uuid=True),
                                ForeignKey("topic_hierarchy.id"),
                                nullable=False)
    current_affair_id     = Column(UUID(as_uuid=True),
                                ForeignKey("current_affairs.id"),
                                nullable=False)
    attempt_year          = Column(Integer, nullable=False)
    link_strength         = Column(Float, nullable=False)
    shared_tags           = Column(ARRAY(String))
    semantic_similarity   = Column(Float)
    recency_score         = Column(Float)
    upsc_importance_score = Column(Float)
    final_rank_score      = Column(Float)
    ai_relevance_note     = Column(Text)
    created_at            = Column(DateTime(timezone=True),
                                server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "topic_id", "current_affair_id", "attempt_year",
            name="uq_tc_links_topic_ca_year"
        ),
    )

    topic = relationship("TopicHierarchy", back_populates="ca_links")

class ConceptChatCache(Base):
    __tablename__ = "concept_chat_cache"

    id                  = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    topic_id            = Column(UUID(as_uuid=True),
                                ForeignKey("topic_hierarchy.id"),
                                nullable=False)
    attempt_year        = Column(Integer, nullable=False)
    concept_explanation = Column(Text)
    prelims_pointers    = Column(JSONB)
    mains_analysis      = Column(Text)
    linked_pyq_ids      = Column(ARRAY(String))
    linked_ca_ids       = Column(ARRAY(UUID(as_uuid=True)))
    upsc_relevance_note = Column(Text)
    generated_by        = Column(String)
    static_version      = Column(String)
    ca_version          = Column(String)
    is_stale            = Column(Boolean, default=False)
    generated_at        = Column(DateTime(timezone=True),
                                server_default=func.now())
    expires_at          = Column(DateTime(timezone=True))
    times_served        = Column(Integer, default=0)

    __table_args__ = (
        UniqueConstraint(
            "topic_id", "attempt_year",
            name="uq_concept_cache_topic_year"
        ),
    )

    topic = relationship("TopicHierarchy", back_populates="concept_cache")