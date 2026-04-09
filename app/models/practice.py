from sqlalchemy import (
    Column, String, Boolean, Integer,
    Float, DateTime, Text, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class TestSession(Base):
    __tablename__ = "test_sessions"

    id              = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    user_id         = Column(UUID(as_uuid=True),
                            ForeignKey("users.id", ondelete="CASCADE"),
                            nullable=False)
    session_type    = Column(String, nullable=False)
    year            = Column(Integer)
    paper           = Column(String)
    mode            = Column(String, default="practice")
    subject_filter  = Column(String)
    total_questions = Column(Integer, default=0)
    attempted       = Column(Integer, default=0)
    correct         = Column(Integer, default=0)
    score           = Column(Float, default=0.0)
    negative_marks  = Column(Float, default=0.0)
    net_score       = Column(Float, default=0.0)
    time_taken_secs = Column(Integer)
    status          = Column(String, default="active")
    started_at      = Column(DateTime(timezone=True),
                            server_default=func.now())
    completed_at    = Column(DateTime(timezone=True))

    user    = relationship("User", back_populates="test_sessions")
    answers = relationship("UserAnswer",
                        back_populates="session",
                        cascade="all, delete-orphan")

class UserAnswer(Base):
    __tablename__ = "user_answers"

    id              = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    user_id         = Column(UUID(as_uuid=True),
                            ForeignKey("users.id", ondelete="CASCADE"),
                            nullable=False)
    session_id      = Column(UUID(as_uuid=True),
                            ForeignKey("test_sessions.id",
                                        ondelete="CASCADE"),
                            nullable=False)
    question_id     = Column(String, nullable=False)
    selected_option = Column(String(1))
    correct_option  = Column(String(1), nullable=False)
    is_correct      = Column(Boolean)
    is_skipped      = Column(Boolean, default=False)
    time_taken_secs = Column(Integer)
    bookmarked      = Column(Boolean, default=False)
    bookmark_note   = Column(Text)
    created_at      = Column(DateTime(timezone=True),
                            server_default=func.now())

    user    = relationship("User")
    session = relationship("TestSession", back_populates="answers")

class MainsSubmission(Base):
    __tablename__ = "mains_submissions"

    id                    = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    user_id               = Column(UUID(as_uuid=True),
                                ForeignKey("users.id", ondelete="CASCADE"),
                                nullable=False)
    question_id           = Column(String,
                                ForeignKey("mains_questions.id"),
                                nullable=False)
    user_answer_text      = Column(Text, nullable=False)
    word_count            = Column(Integer)
    score_introduction    = Column(Float)
    score_content         = Column(Float)
    score_structure       = Column(Float)
    score_examples        = Column(Float)
    score_conclusion      = Column(Float)
    total_score           = Column(Float)
    feedback_introduction = Column(Text)
    feedback_content      = Column(Text)
    feedback_structure    = Column(Text)
    feedback_examples     = Column(Text)
    feedback_conclusion   = Column(Text)
    missed_keywords       = Column(ARRAY(String))
    overall_feedback      = Column(Text)
    evaluated_by          = Column(String)
    evaluated_at          = Column(DateTime(timezone=True))
    created_at            = Column(DateTime(timezone=True),
                                server_default=func.now())

    user     = relationship("User")
    question = relationship("MainsQuestion", back_populates="submissions")