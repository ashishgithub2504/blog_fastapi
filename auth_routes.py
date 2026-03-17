from fastapi import APIRouter, HTTPException, Depends, status
from datetime import datetime, timezone

from database import user_collection
from schemas import (
    UserRegister, UserLogin, TokenResponse,
    RefreshTokenRequest, UserResponse, ChangePasswordRequest, MessageResponse
)
from security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token,
    decode_token, get_current_active_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ─── Helper ──────────────────────────────────────────────────────────────────

def user_serializer(user) -> dict:
    return {
        "id": str(user["_id"]),
        "full_name": user["full_name"],
        "email": user["email"],
        "is_active": user.get("is_active", True),
        "created_at": user["created_at"],
    }


# ─── REGISTER ────────────────────────────────────────────────────────────────

@router.post(
    "/register",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user"
)
async def register(user: UserRegister):
    """
    Register a new user account:
    - **full_name**: Full name of the user
    - **email**: Valid email address (must be unique)
    - **password**: Password (minimum 6 characters)
    """
    existing_user = await user_collection.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    now = datetime.now(timezone.utc)
    user_data = {
        "full_name": user.full_name,
        "email": user.email,
        "password": hash_password(user.password),
        "is_active": True,
        "created_at": now,
        "updated_at": now,
    }

    result = await user_collection.insert_one(user_data)
    return {"message": "User registered successfully", "id": str(result.inserted_id)}


# ─── LOGIN ───────────────────────────────────────────────────────────────────

@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and get JWT tokens"
)
async def login(user: UserLogin):
    """
    Login with email and password to receive:
    - **access_token**: Short-lived token for API access (30 mins)
    - **refresh_token**: Long-lived token to refresh access (7 days)
    """
    db_user = await user_collection.find_one({"email": user.email})

    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not db_user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated. Contact support."
        )

    token_data = {"sub": db_user["email"]}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


# ─── REFRESH TOKEN ───────────────────────────────────────────────────────────

@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token using refresh token"
)
async def refresh_token(body: RefreshTokenRequest):
    """
    Use your **refresh_token** to get a new access token without logging in again.
    """
    payload = decode_token(body.refresh_token)

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    email = payload.get("sub")
    user = await user_collection.find_one({"email": email})

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    token_data = {"sub": email}
    new_access_token = create_access_token(token_data)
    new_refresh_token = create_refresh_token(token_data)

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


# ─── GET PROFILE ─────────────────────────────────────────────────────────────

@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current logged-in user profile"
)
async def get_profile(current_user=Depends(get_current_active_user)):
    """
    Returns the profile of the currently authenticated user.
    Requires **Bearer token** in Authorization header.
    """
    return user_serializer(current_user)


# ─── CHANGE PASSWORD ─────────────────────────────────────────────────────────

@router.put(
    "/change-password",
    response_model=MessageResponse,
    summary="Change user password"
)
async def change_password(
    body: ChangePasswordRequest,
    current_user=Depends(get_current_active_user)
):
    """
    Change the password for the currently authenticated user.
    - **current_password**: Your existing password
    - **new_password**: New password (minimum 6 characters)
    """
    if not verify_password(body.current_password, current_user["password"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    new_hashed = hash_password(body.new_password)
    await user_collection.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"password": new_hashed, "updated_at": datetime.now(timezone.utc)}}
    )

    return {"message": "Password changed successfully"}


# ─── DEACTIVATE ACCOUNT ──────────────────────────────────────────────────────

@router.delete(
    "/deactivate",
    response_model=MessageResponse,
    summary="Deactivate user account"
)
async def deactivate_account(current_user=Depends(get_current_active_user)):
    """
    Deactivate the currently authenticated user account.
    """
    await user_collection.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"is_active": False, "updated_at": datetime.now(timezone.utc)}}
    )
    return {"message": "Account deactivated successfully"}
