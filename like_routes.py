from fastapi import APIRouter, HTTPException, status
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from pymongo.errors import DuplicateKeyError

from database import like_collection, blog_collection
from schemas import LikeCreation

router = APIRouter(prefix="/likes", tags=["Likes"])


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    summary="Create a new like or dislike (Login Required)"
)
async def like(like: LikeCreation):

    # ── Fix 1: Validate action value ──────────────────────────
    if like.action not in ("like", "dislike"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="action must be 'like' or 'dislike'"
        )

    # ── Fix 2: Validate blog_id format ────────────────────────
    try:
        obj_id = ObjectId(like.blog_id)
    except (InvalidId, Exception):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid blog_id format"
        )

    # ── Fix 3: Check blog exists ──────────────────────────────
    blog = await blog_collection.find_one({"_id": obj_id})
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )

    # ── Fix 4: Insert with duplicate protection ───────────────
    now = datetime.now(timezone.utc)
    like_data = {
        "blog_id":    like.blog_id,
        "user_id":    like.user_id,
        "user_email": like.user_email,
        "action":     like.action,
        "created_at": now,
        "updated_at": now,
    }

    try:
        result = await like_collection.insert_one(like_data)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already reacted to this blog"
        )

    # ── Fix 5: return inside function (correct indentation) ───
    return {
        "message": "Reaction added successfully",
        "id":      str(result.inserted_id)
    }