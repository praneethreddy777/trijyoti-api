from sqlalchemy import (
    Column, String, Boolean, Integer,
    Float, DateTime, Date, Text,
    ForeignKey, UniqueConstraint, text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class UserProgress(Base):
    __tablename__ = "user_progress"

    id              = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    user_id         = Column(UUID(as_uuid=True),
                            ForeignKey("users.id", ondelete="CASCADE"),
                            nullable=False)
    subject         = Column(String, nullable=False)
    topic           = Column(String)
    exam_type       = Column(String, nullable=False)
    total_attempted = Column(Integer, default=0)
    total_correct   = Column(Integer, default=0)
    accuracy_pct    = Column(Float, default=0.0)
    avg_time_secs   = Column(Float, default=0.0)
    is_weak_area    = Column(Boolean, default=False)
    last_practiced  = Column(DateTime(timezone=True))
    streak_days     = Column(Integer, default=0)
    updated_at      = Column(DateTime(timezone=True),
                            server_default=func.now(),
                            onupdate=func.now())

    __table_args__ = (
        UniqueConstraint(
            "user_id", "subject", "topic", "exam_type",
            name="uq_user_progress_user_subject_topic_exam"
        ),
    )

    user = relationship("User", back_populates="progress")

class DailyStat(Base):
    __tablename__ = "daily_stats"

    id                    = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    user_id               = Column(UUID(as_uuid=True),
                                ForeignKey("users.id", ondelete="CASCADE"),
                                nullable=False)
    date                  = Column(Date, server_default=func.current_date())
    questions_attempted   = Column(Integer, default=0)
    questions_correct     = Column(Integer, default=0)
    mains_answers_written = Column(Integer, default=0)
    study_time_mins       = Column(Integer, default=0)
    concept_chat_queries  = Column(Integer, default=0)
    current_affairs_read  = Column(Integer, default=0)
    target_met            = Column(Boolean, default=False)

    __table_args__ = (
        UniqueConstraint(
            "user_id", "date",
            name="uq_daily_stats_user_date"
        ),
    )

    user = relationship("User", back_populates="daily_stats")

class Bookmark(Base):
    __tablename__ = "bookmarks"

    id           = Column(UUID(as_uuid=True), primary_key=True,
                        server_default=text("uuid_generate_v4()"))
    user_id      = Column(UUID(as_uuid=True),
                        ForeignKey("users.id", ondelete="CASCADE"),
                        nullable=False)
    content_type = Column(String, nullable=False)
    content_id   = Column(String, nullable=False)
    note         = Column(Text)
    created_at   = Column(DateTime(timezone=True),
                        server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "user_id", "content_type", "content_id",
            name="uq_bookmarks_user_type_content"
        ),
    )

    user = relationship("User", back_populates="bookmarks")