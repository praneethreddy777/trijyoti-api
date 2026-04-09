from sqlalchemy import (
    Column, String, Boolean, Integer,
    Float, DateTime, Text, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class MainsQuestion(Base):
    __tablename__ = "mains_questions"

    id              = Column(String, primary_key=True)
    paper           = Column(String, nullable=False)
    year            = Column(Integer, nullable=False)
    question_number = Column(Integer, nullable=False)
    question_text   = Column(Text, nullable=False)
    word_limit      = Column(Integer)
    marks           = Column(Integer)
    subject         = Column(String)
    topic           = Column(String)
    subtopic        = Column(String)
    source_file     = Column(String, nullable=False)
    verified        = Column(Boolean, default=False)
    qdrant_id       = Column(String)
    created_at      = Column(DateTime(timezone=True),
                            server_default=func.now())

    model_answer = relationship("MainsModelAnswer",
                                back_populates="question",
                                uselist=False,
                                cascade="all, delete-orphan")
    submissions  = relationship("MainsSubmission",
                                back_populates="question")

class MainsModelAnswer(Base):
    __tablename__ = "mains_model_answers"

    question_id        = Column(String,
                                ForeignKey("mains_questions.id",
                                        ondelete="CASCADE"),
                                primary_key=True)
    model_answer       = Column(Text, nullable=False)
    introduction       = Column(Text)
    body_points        = Column(ARRAY(Text))
    conclusion         = Column(Text)
    important_keywords = Column(ARRAY(String))
    case_studies       = Column(ARRAY(String))
    related_topics     = Column(ARRAY(String))
    generated_by       = Column(String, nullable=False)
    generated_at       = Column(DateTime(timezone=True),
                                server_default=func.now())
    times_served       = Column(Integer, default=0)

    question = relationship("MainsQuestion", back_populates="model_answer")