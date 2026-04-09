from sqlalchemy import (
    Column, String, Boolean, Integer,
    Float, DateTime, Text, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class PYQQuestion(Base):
    __tablename__ = "pyq_questions"

    id              = Column(String, primary_key=True)
    exam_type       = Column(String, nullable=False)
    paper           = Column(String, nullable=False)
    year            = Column(Integer, nullable=False)
    question_number = Column(Integer, nullable=False)
    question_text   = Column(Text, nullable=False)
    option_a        = Column(Text, nullable=False)
    option_b        = Column(Text, nullable=False)
    option_c        = Column(Text, nullable=False)
    option_d        = Column(Text, nullable=False)
    subject         = Column(String)
    topic           = Column(String)
    subtopic        = Column(String)
    difficulty      = Column(String)
    has_image       = Column(Boolean, default=False)
    image_r2_path   = Column(String)
    source_file     = Column(String, nullable=False)
    verified        = Column(Boolean, default=False)
    qdrant_id       = Column(String)
    created_at      = Column(DateTime(timezone=True),
                            server_default=func.now())

    answer      = relationship("PYQAnswer",
                            back_populates="question",
                            cascade="all, delete-orphan")
    explanation = relationship("PYQExplanation",
                            back_populates="question",
                            uselist=False,
                            cascade="all, delete-orphan")

class PYQAnswer(Base):
    __tablename__ = "pyq_answers"

    question_id       = Column(String,
                            ForeignKey("pyq_questions.id",
                                        ondelete="CASCADE"),
                            primary_key=True)
    correct_option    = Column(String(1), nullable=False)
    answer_key_source = Column(String, nullable=False)
    verified          = Column(Boolean, default=False)
    created_at        = Column(DateTime(timezone=True),
                            server_default=func.now())

    question = relationship("PYQQuestion", back_populates="answer")

class PYQExplanation(Base):
    __tablename__ = "pyq_explanations"

    question_id          = Column(String,
                                ForeignKey("pyq_questions.id",
                                            ondelete="CASCADE"),
                                primary_key=True)
    explanation          = Column(Text, nullable=False)
    why_a_wrong          = Column(Text)
    why_b_wrong          = Column(Text)
    why_c_wrong          = Column(Text)
    why_d_wrong          = Column(Text)
    related_topics       = Column(ARRAY(String))
    upsc_angle           = Column(Text)
    related_syllabus_ids = Column(ARRAY(UUID(as_uuid=True)))
    generated_by         = Column(String, nullable=False)
    generated_at         = Column(DateTime(timezone=True),
                                server_default=func.now())
    times_served         = Column(Integer, default=0)
    last_served          = Column(DateTime(timezone=True))

    question = relationship("PYQQuestion", back_populates="explanation")