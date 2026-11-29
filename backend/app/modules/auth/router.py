
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.core.dependencies import (
    get_current_user,
    get_supabase_auth_user,
)
from app.models.user import User
from app.schemas.user import UserResponse

router = APIRouter()


@router.post("/sync-profile", response_model=UserResponse)
def sync_profile(
    auth_user: dict = Depends(get_supabase_auth_user),
    db: Session = Depends(get_db),
):
    supabase_uid = auth_user["id"]
    email = auth_user["email"].strip().lower()

    # Only verified Supabase accounts can be linked.
    if not (
        auth_user.get("email_confirmed_at")
        or auth_user.get("confirmed_at")
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email first",
        )

    user = db.query(User).filter(
        User.supabase_uid == supabase_uid
    ).first()

    if user:
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account is inactive",
            )

        return user

    # Link an existing CareerVerse account by verified email.
    user = db.query(User).filter(
        User.email == email
    ).first()

    metadata = auth_user.get("user_metadata") or {}
    full_name = (
        metadata.get("full_name")
        or metadata.get("name")
        or email.split("@")[0]
    )
    full_name = str(full_name).strip()[:150] or email.split("@")[0]

    if user:
        if user.supabase_uid and user.supabase_uid != supabase_uid:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This account is already linked to another identity",
            )

        user.supabase_uid = supabase_uid
        user.is_verified = True

    else:
        user = User(
            supabase_uid=supabase_uid,
            email=email,
            full_name=full_name,
            hashed_password=None,
            is_active=True,
            is_verified=True,
            total_xp=0,
        )
        db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()

        # Handle a concurrent synchronization request.
        user = db.query(User).filter(
            User.supabase_uid == supabase_uid
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Could not synchronize your account",
            )

    return user


@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user
