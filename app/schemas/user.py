from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from uuid import UUID
from datetime import datetime
import re

# ── REQUEST SCHEMAS (what user sends) ─────────────────

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    phone_number: str
    target_year: Optional[int] = None
    optional_subject: Optional[str] = None

    @field_validator("password")
    @classmethod
    def password_must_be_strong(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one number")
        return v
    
    @field_validator("phone_number")
    @classmethod
    def phone_must_be_valid(cls, v):
        # Remove spaces and dashes
        cleaned = re.sub(r"[\s\-\(\)]", "", v)
        # Accept Indian numbers: +91XXXXXXXXXX or 10-digit
        if not re.match(r"^(\+91)?[6-9]\d{9}$", cleaned):
            raise ValueError(
                "Enter a valid Indian mobile number "
                "(e.g. 9876543210 or +919876543210)"
            )
        # Normalize to +91 format
        if not cleaned.startswith("+91"):
            cleaned = "+91" + cleaned
        return cleaned

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("Name cannot be empty")
        return v.strip()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    optional_subject: Optional[str] = None
    target_year: Optional[int] = None
    avatar_url: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def password_must_be_strong(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(c.isupper() for c in v):
            raise ValueError("Must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Must contain at least one number")
        return v


class GoogleAuthRequest(BaseModel):
    code: str          # Authorization code from Google


# ── RESPONSE SCHEMAS (what API returns) ───────────────

class UserResponse(BaseModel):
    id: UUID
    email: str
    name: str
    phone_number: Optional[str] = None
    avatar_url: Optional[str]
    plan: str
    optional_subject: Optional[str]
    target_year: Optional[int]
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class MessageResponse(BaseModel):
    message: str
    success: bool = True