from sqlalchemy import (
    Column, String, Boolean, Integer,
    Float, DateTime, Date, Text,
    ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class UserStrategyProfile(Base):
    __tablename__ = "user_strategy_profile"

    user_id           = Column(UUID(as_uuid=True),
                            ForeignKey("users.id", ondelete="CASCADE"),
                            primary_key=True)
    target_exam       = Column(String, nullable=False)
    attempt_number    = Column(Integer, nullable=False)
    daily_study_hours = Column(Float, nullable=False)
    level             = Column(String, nullable=False)
    optional_subject  = Column(String)
    target_exam_date  = Column(Date)
    days_left         = Column(Integer)
    updated_at        = Column(DateTime(timezone=True),
                            server_default=func.now(),
                            onupdate=func.now())

    user = relationship("User", back_populates="strategy_profile")

class StudyPlan(Base):
    __tablename__ = "study_plans"

    id                  = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    user_id             = Column(UUID(as_uuid=True),
                                ForeignKey("users.id", ondelete="CASCADE"),
                                nullable=False)
    plan_data           = Column(JSONB, nullable=False)
    generated_by        = Column(String, default="claude-sonnet")
    valid_from          = Column(Date, nullable=False)
    valid_until         = Column(Date, nullable=False)
    is_active           = Column(Boolean, default=True)
    missed_days_count   = Column(Integer, default=0)
    missed_dates        = Column(ARRAY(Date))
    adaptation_count    = Column(Integer, default=0)
    regenerated_count   = Column(Integer, default=0)
    last_adapted_at     = Column(DateTime(timezone=True))
    replan_needed       = Column(Boolean, default=False)
    replan_prompt_shown = Column(Boolean, default=False)
    replan_requested    = Column(Boolean, default=False)
    created_at          = Column(DateTime(timezone=True),
                                server_default=func.now())

    user        = relationship("User", back_populates="study_plans")
    adaptations = relationship("PlanAdaptation",
                            back_populates="plan",
                            cascade="all, delete-orphan")

class PlanAdaptation(Base):
    __tablename__ = "plan_adaptations"

    id                      = Column(UUID(as_uuid=True), primary_key=True,
                                    server_default=text("uuid_generate_v4()"))
    user_id                 = Column(UUID(as_uuid=True),
                                    ForeignKey("users.id", ondelete="CASCADE"),
                                    nullable=False)
    plan_id                 = Column(UUID(as_uuid=True),
                                    ForeignKey("study_plans.id",
                                                ondelete="CASCADE"),
                                    nullable=False)
    adaptation_type         = Column(String, nullable=False)
    missed_date             = Column(Date)
    consecutive_missed_days = Column(Integer, default=1)
    topics_redistributed    = Column(ARRAY(String))
    days_left_to_exam       = Column(Integer)
    previous_plan           = Column(JSONB, nullable=False)
    new_plan                = Column(JSONB, nullable=False)
    adaptation_reason       = Column(Text)
    user_confirmed          = Column(Boolean, default=False)
    confirmed_at            = Column(DateTime(timezone=True))
    created_at              = Column(DateTime(timezone=True),
                                    server_default=func.now())

    user = relationship("User")
    plan = relationship("StudyPlan", back_populates="adaptations")