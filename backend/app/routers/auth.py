
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_password_reset_token,
    hash_password_reset_token,
)
from app.database.connection import get_db
from app.models import User
from app.schemas.auth import (
    RegisterInput,
    LoginInput,
    ForgotPasswordInput,
    ResetPasswordInput,
)
from app.schemas.common import success


router = APIRouter(prefix="/api/auth", tags=["Authentication"])

RESET_TOKEN_EXPIRE_MINUTES = 15


def user_payload(user: User):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
    }


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterInput,
    db: Session = Depends(get_db),
):
    email = payload.email.lower()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists",
        )

    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return success(user_payload(user), "Account created successfully")


@router.post("/login")
def login(
    payload: LoginInput,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(
        User.email == payload.email.lower()
    ).first()

    if user is None or not verify_password(
        payload.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    return success(
        {
            "access_token": create_access_token(user.id),
            "token_type": "bearer",
            "user": user_payload(user),
        },
        "Login successful",
    )


@router.post("/forgot-password")
def forgot_password(
    payload: ForgotPasswordInput,
    db: Session = Depends(get_db),
):
    """
    Generate a password-reset link.

    In development, the reset URL is returned in the response.
    In production, the response does not expose the reset token.
    An email service must be configured for production delivery.
    """

    email = payload.email.lower()

    user = db.query(User).filter(User.email == email).first()

    # Always use the same response message to avoid revealing
    # whether an email address has an account.
    response_message = (
        "If an account exists for this email, "
        "password reset instructions have been generated."
    )

    if user is None:
        return success(
            {"reset_url": None},
            response_message,
        )

    # Generate a secure random token and its SHA-256 hash.
    raw_token, token_hash = create_password_reset_token()

    # Save only the token hash in the database.
    user.password_reset_token_hash = token_hash

    user.password_reset_expires_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=RESET_TOKEN_EXPIRE_MINUTES)
    )

    db.commit()

    # Build a frontend reset URL using the configured frontend origin.
    allowed_origins = settings.allowed_origins

    frontend_url = (
        allowed_origins[0]
        if allowed_origins
        else "http://localhost:8080"
    ).rstrip("/")

    reset_url = (
        f"{frontend_url}/reset-password?"
        f"{urlencode({'token': raw_token})}"
    )

    # Development-only: return the URL so it can be tested
    # through Swagger UI before configuring an email service.
    if settings.environment.lower() == "development":
        return success(
            {"reset_url": reset_url},
            response_message,
        )

    return success(
        None,
        response_message,
    )


@router.post("/reset-password")
def reset_password(
    payload: ResetPasswordInput,
    db: Session = Depends(get_db),
):
    """Validate a one-time reset token and update the password."""

    token_hash = hash_password_reset_token(payload.token)

    user = db.query(User).filter(
        User.password_reset_token_hash == token_hash
    ).first()

    if user is None or user.password_reset_expires_at is None:
        raise HTTPException(
            status_code=400,
            detail="Password reset link is invalid or has expired.",
        )

    expires_at = user.password_reset_expires_at

    # Handle databases/drivers that may return a naive datetime.
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        user.password_reset_token_hash = None
        user.password_reset_expires_at = None
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Password reset link is invalid or has expired.",
        )

    # Update the password using the existing Argon2 implementation.
    user.password_hash = hash_password(payload.password)

    # Invalidate the reset token after successful use.
    user.password_reset_token_hash = None
    user.password_reset_expires_at = None

    db.commit()

    return success(
        None,
        "Password reset successfully. Please sign in with your new password.",
    )


@router.post("/logout")
def logout(user: User = Depends(get_current_user)):
    # JWT access tokens are stateless.
    # The client discards its access token on logout.
    return success(
        {"logged_out": True},
        "Logged out. Remove the access token from this browser.",
    )


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return success(user_payload(user))
