from sqlalchemy import (
    Column, String, Boolean, Integer,
    Numeric, DateTime, Date, ForeignKey, text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class User(Base):
    __tablename__ = "users"

    id               = Column(UUID(as_uuid=True), primary_key=True,
                            server_default=text("uuid_generate_v4()"))
    email            = Column(String, unique=True, nullable=False)
    name             = Column(String, nullable=False)
    avatar_url       = Column(String)
    phone_number     = Column(String, unique=True)
    auth_provider    = Column(String, default="email")
    google_id        = Column(String, unique=True)
    password_hash    = Column(String)
    plan             = Column(String, default="free")
    plan_expires_at  = Column(DateTime(timezone=True))
    optional_subject = Column(String)
    target_year      = Column(Integer)
    is_verified      = Column(Boolean, default=False)
    is_active        = Column(Boolean, default=True)
    last_active      = Column(DateTime(timezone=True))
    created_at       = Column(DateTime(timezone=True),
                            server_default=func.now())
    updated_at       = Column(DateTime(timezone=True),
                            server_default=func.now(),
                            onupdate=func.now())

    subscriptions    = relationship("Subscription",
                                    back_populates="user",
                                    cascade="all, delete-orphan")
    usage_limits     = relationship("UsageLimit",
                                    back_populates="user",
                                    cascade="all, delete-orphan")
    test_sessions    = relationship("TestSession",
                                    back_populates="user",
                                    cascade="all, delete-orphan")
    progress         = relationship("UserProgress",
                                    back_populates="user",
                                    cascade="all, delete-orphan")
    daily_stats      = relationship("DailyStat",
                                    back_populates="user",
                                    cascade="all, delete-orphan")
    bookmarks        = relationship("Bookmark",
                                    back_populates="user",
                                    cascade="all, delete-orphan")
    strategy_profile = relationship("UserStrategyProfile",
                                    back_populates="user",
                                    uselist=False,
                                    cascade="all, delete-orphan")
    study_plans      = relationship("StudyPlan",
                                    back_populates="user",
                                    cascade="all, delete-orphan")

class Subscription(Base):
    __tablename__ = "subscriptions"

    id                 = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    user_id            = Column(UUID(as_uuid=True),
                                ForeignKey("users.id", ondelete="CASCADE"),
                                nullable=False)
    plan               = Column(String, nullable=False)
    status             = Column(String, default="active")
    started_at         = Column(DateTime(timezone=True),
                                server_default=func.now())
    expires_at         = Column(DateTime(timezone=True), nullable=False)
    amount_paid        = Column(Numeric(10, 2))
    currency           = Column(String, default="INR")
    payment_id         = Column(String)
    razorpay_order_id  = Column(String)
    razorpay_signature = Column(String)
    created_at         = Column(DateTime(timezone=True),
                                server_default=func.now())

    user = relationship("User", back_populates="subscriptions")

class UsageLimit(Base):
    __tablename__ = "usage_limits"

    id                   = Column(UUID(as_uuid=True), primary_key=True,
                                server_default=text("uuid_generate_v4()"))
    user_id              = Column(UUID(as_uuid=True),
                                ForeignKey("users.id", ondelete="CASCADE"),
                                nullable=False)
    date                 = Column(Date, server_default=func.current_date())
    prelims_attempts     = Column(Integer, default=0)
    csat_attempts        = Column(Integer, default=0)
    mains_attempts       = Column(Integer, default=0)
    essay_attempts       = Column(Integer, default=0)
    concept_chat_queries = Column(Integer, default=0)

    user = relationship("User", back_populates="usage_limits")

    __table_args__ = (
        {"comment": "Free tier: prelims=5, csat=5, mains=2, essay=1, chat=10 per day"},
    )