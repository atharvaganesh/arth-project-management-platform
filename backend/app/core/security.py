
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, VerifyMismatchError

from app.core.config import settings


password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """Hash a user's password using Argon2."""
    return password_hasher.hash(password)


def verify_password(password: str, encoded: str) -> bool:
    """Verify a password against its Argon2 hash."""
    try:
        return password_hasher.verify(encoded, password)
    except (VerifyMismatchError, VerificationError, ValueError):
        return False


def create_access_token(user_id: int) -> str:
    """Create a JWT access token for an authenticated user."""
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.access_token_expire_minutes
        ),
    }

    return jwt.encode(
        payload,
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> int:
    """Decode a JWT and return the user ID."""
    payload = jwt.decode(
        token,
        settings.secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    return int(payload["sub"])


def create_password_reset_token() -> tuple[str, str]:
    """
    Generate a secure password-reset token.

    Returns:
        tuple: (raw_token, token_hash)

    Only the token hash should be stored in the database.
    """
    raw_token = secrets.token_urlsafe(32)
    token_hash = hash_password_reset_token(raw_token)

    return raw_token, token_hash


def hash_password_reset_token(token: str) -> str:
    """Create a SHA-256 hash of a password-reset token."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
