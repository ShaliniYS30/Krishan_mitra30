"""Authentication and farmer profile routes."""

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from ..auth import (
    bearer_scheme,
    create_access_token,
    get_current_user,
    hash_password,
    revoke_token,
    verify_password,
)
from ..database import db_session
from ..models import AuthResponse, UserLogin, UserProfileUpdate, UserPublic, UserRegister

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_farmer(payload: UserRegister):
    """Register a new farmer account and return an access token."""
    clean_phone = payload.phone.strip()
    clean_email = (payload.email or "").strip()
    now_iso = datetime.now(timezone.utc).isoformat()
    password_hash = hash_password(payload.password)

    with db_session() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE phone = ?", (clean_phone,)
        ).fetchone()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A farmer account with this phone number already exists.",
            )

        cursor = conn.execute(
            """
            INSERT INTO users
            (full_name, phone, email, password_hash, location, preferred_language,
             farm_size_acres, primary_crops, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.full_name.strip(),
                clean_phone,
                clean_email,
                password_hash,
                payload.location.strip(),
                payload.preferred_language,
                payload.farm_size_acres,
                payload.primary_crops.strip(),
                now_iso,
            ),
        )
        user_id = int(cursor.lastrowid)
        row = conn.execute(
            """
            SELECT id, full_name, phone, email, location, preferred_language,
                   farm_size_acres, primary_crops, created_at
            FROM users WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

    user = UserPublic(**dict(row))
    token = create_access_token(user.id, user.phone)
    return AuthResponse(access_token=token, user=user)


@router.post("/login", response_model=AuthResponse)
def login_farmer(payload: UserLogin):
    """Authenticate an existing farmer using phone number (or email) and password."""
    identifier = payload.phone.strip()
    with db_session() as conn:
        row = conn.execute(
            """
            SELECT id, full_name, phone, email, password_hash, location,
                   preferred_language, farm_size_acres, primary_crops, created_at
            FROM users
            WHERE phone = ? OR (email != '' AND LOWER(email) = LOWER(?))
            """,
            (identifier, identifier),
        ).fetchone()

    if row is None or not verify_password(payload.password, row["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone/email or password.",
        )

    user_data = dict(row)
    user_data.pop("password_hash", None)
    user = UserPublic(**user_data)
    token = create_access_token(user.id, user.phone)
    return AuthResponse(access_token=token, user=user)


@router.post("/logout")
def logout_farmer(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
):
    """Revoke the current JWT bearer token."""
    if credentials and credentials.credentials:
        revoke_token(credentials.credentials)
    return {"message": "Logged out successfully."}


@router.get("/me", response_model=UserPublic)
def get_profile(current_user: UserPublic = Depends(get_current_user)):
    """Return the authenticated farmer's profile."""
    return current_user


@router.put("/me", response_model=UserPublic)
def update_profile(
    updates: UserProfileUpdate,
    current_user: UserPublic = Depends(get_current_user),
):
    """Update the authenticated farmer's profile details in SQLite."""
    fields = {}
    if updates.full_name is not None:
        fields["full_name"] = updates.full_name.strip()
    if updates.email is not None:
        fields["email"] = updates.email.strip()
    if updates.location is not None:
        fields["location"] = updates.location.strip()
    if updates.preferred_language is not None:
        fields["preferred_language"] = updates.preferred_language
    if updates.farm_size_acres is not None:
        fields["farm_size_acres"] = updates.farm_size_acres
    if updates.primary_crops is not None:
        fields["primary_crops"] = updates.primary_crops.strip()

    if not fields:
        return current_user

    assignments = ", ".join(f"{col} = ?" for col in fields.keys())
    values = list(fields.values()) + [current_user.id]

    with db_session() as conn:
        conn.execute(f"UPDATE users SET {assignments} WHERE id = ?", values)
        row = conn.execute(
            """
            SELECT id, full_name, phone, email, location, preferred_language,
                   farm_size_acres, primary_crops, created_at
            FROM users WHERE id = ?
            """,
            (current_user.id,),
        ).fetchone()

    return UserPublic(**dict(row))
