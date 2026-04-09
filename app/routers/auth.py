from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
import httpx

from app.core.database import get_db
from app.core.config import settings
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
)
from app.models.user import User
from app.services.email import send_reset_password_email
from app.schemas.user import (
    RegisterRequest,
    LoginRequest,
    UpdateProfileRequest,
    RefreshTokenRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    GoogleAuthRequest,
    UserResponse,
    AuthResponse,
    MessageResponse,
)

router = APIRouter()


# ── HELPER ────────────────────────────────────────────

def build_auth_response(user: User) -> AuthResponse:
    """Build the standard auth response with tokens + user"""
    access_token  = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    return AuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user)
    )


# ── REGISTER ──────────────────────────────────────────

@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account"
)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.email == request.email.lower()))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists"
        )
    
    # ... existing email check above ...
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists"
        )

    # --- 1. ADD THIS NEW PHONE CHECK BLOCK ---
    phone_result = await db.execute(select(User).where(User.phone_number == request.phone_number))
    existing_phone = phone_result.scalar_one_or_none()

    if existing_phone:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this phone number already exists"
        )
    

    new_user = User(
        email           = request.email.lower(),
        name            = request.name,
        phone_number   = request.phone_number,
        password_hash   = hash_password(request.password),
        auth_provider   = "email",
        plan            = "free",
        target_year     = request.target_year,
        optional_subject= request.optional_subject,
        is_verified     = False,
        is_active       = True,
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return build_auth_response(new_user)


# ── LOGIN ─────────────────────────────────────────────

@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Login with email and password"
)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.email == request.email.lower()))
    user = result.scalar_one_or_none()

    if not user or not user.password_hash:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    if not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Your account has been deactivated")

    user.last_active = datetime.utcnow()
    await db.commit()
    await db.refresh(user)

    return build_auth_response(user)


# ── GET CURRENT USER ──────────────────────────────────

@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current logged in user profile"
)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)


# ── UPDATE PROFILE ────────────────────────────────────

@router.put(
    "/me",
    response_model=UserResponse,
    summary="Update current user profile"
)
async def update_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if request.name is not None:
        current_user.name = request.name.strip()
    if request.optional_subject is not None:
        current_user.optional_subject = request.optional_subject
    if request.target_year is not None:
        current_user.target_year = request.target_year
    if request.avatar_url is not None:
        current_user.avatar_url = request.avatar_url

    await db.commit()
    await db.refresh(current_user)

    return UserResponse.model_validate(current_user)


# ── REFRESH TOKEN ─────────────────────────────────────

@router.post(
    "/refresh",
    response_model=AuthResponse,
    summary="Get new access token using refresh token"
)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    payload = decode_token(request.refresh_token)

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type — provide a refresh token")

    user_id = payload.get("sub")
    result  = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or deactivated")

    return build_auth_response(user)


# ── LOGOUT ────────────────────────────────────────────

@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Logout current user"
)
async def logout(current_user: User = Depends(get_current_user)):
    return MessageResponse(message="Logged out successfully", success=True)


# ── GOOGLE OAUTH ──────────────────────────────────────

@router.get(
    "/google",
    summary="Get Google OAuth redirect URL"
)
async def google_auth_url():
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Google OAuth is not configured")

    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={settings.GOOGLE_CLIENT_ID}"
        f"&redirect_uri={settings.GOOGLE_REDIRECT_URI}"
        "&response_type=code"
        "&scope=openid email profile"
        "&access_type=offline"
    )
    return {"url": google_auth_url}


@router.get(
    "/google/callback",
    response_model=AuthResponse,
    summary="Google OAuth callback"
)
async def google_callback(code: str, db: AsyncSession = Depends(get_db)):
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Google OAuth is not configured")

    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code"          : code,
                "client_id"     : settings.GOOGLE_CLIENT_ID,
                "client_secret" : settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri"  : settings.GOOGLE_REDIRECT_URI,
                "grant_type"    : "authorization_code",
            }
        )

        if token_response.status_code != 200:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to exchange Google authorization code")

        token_data    = token_response.json()
        google_token  = token_data.get("access_token")

        user_response = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {google_token}"}
        )

        if user_response.status_code != 200:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to fetch user info from Google")

        google_user = user_response.json()
        google_id   = google_user.get("id")
        email       = google_user.get("email", "").lower()
        name        = google_user.get("name", "")
        avatar_url  = google_user.get("picture")

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if user:
        if not user.google_id:
            user.google_id = google_id
        user.avatar_url  = avatar_url
        user.last_active = datetime.utcnow()
        await db.commit()
        await db.refresh(user)
    else:
        user = User(
            email         = email,
            name          = name,
            avatar_url    = avatar_url,
            google_id     = google_id,
            auth_provider = "google",
            plan          = "free",
            is_verified   = True,
            is_active     = True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    return build_auth_response(user)


# ── FORGOT PASSWORD (PRODUCTION-READY) ────────────────

@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    summary="Request password reset email"
)
async def forgot_password(
    request: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.email == request.email.lower()))
    user = result.scalar_one_or_none()

    if not user:
        return MessageResponse(message="If an account exists, a reset link has been sent", success=True)

    if user.auth_provider == "google":
        return MessageResponse(message="This account uses Google login. Please sign in with Google.", success=False)

    reset_token = create_access_token(
        data={"sub": str(user.id), "purpose": "password_reset"},
        expires_delta=__import__('datetime').timedelta(hours=1)
    )

# --- ADD THESE TWO LINES FOR LOCAL TESTING ---
    print("\n\n=== DEV RESET TOKEN ===")
    print(reset_token)
    print("=======================\n\n")
    
    # Use a background task so the API responds instantly without waiting for the email server
    background_tasks.add_task(send_reset_password_email, user.email, reset_token)

    return MessageResponse(
        message="If an account exists, a reset link has been sent to your email.",
        success=True
    )


# ── RESET PASSWORD ────────────────────────────────────

@router.post(
    "/reset-password",
    response_model=MessageResponse,
    summary="Reset password using token from email"
)
async def reset_password(
    request: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    payload = decode_token(request.token)

    if payload.get("purpose") != "password_reset":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset token")

    user_id = payload.get("sub")
    result  = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.password_hash = hash_password(request.new_password)
    await db.commit()

    return MessageResponse(message="Password reset successfully. Please login with your new password.", success=True)