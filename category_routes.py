from fastapi import APIRouter, HTTPException, Query, status
from bson import ObjectId
from bson.errors import InvalidId
from datetime import datetime, timezone
import re

from database import category_collection, blog_collection
from schemas import (
    CategoryCreate, CategoryUpdate,
    CategoryResponse, CategoryListResponse, MessageResponse
)

router = APIRouter(prefix="/categories", tags=["Categories"])


# ─── Helper Functions ─────────────────────────────────────────────────────────

def validate_object_id(id: str, label: str = "ID"):
    try:
        return ObjectId(id)
    except (InvalidId, Exception):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {label} format: '{id}'"
        )


def generate_slug(name: str) -> str:
    """Convert name to URL-friendly slug. e.g. 'Web Development' → 'web-development'"""
    slug = name.lower().strip()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_]+', '-', slug)
    slug = re.sub(r'-+', '-', slug)
    return slug


def category_serializer(cat, blog_count: int = 0) -> dict:
    return {
        "id": str(cat["_id"]),
        "name": cat["name"],
        "description": cat.get("description"),
        "slug": cat.get("slug", ""),
        "is_active": cat.get("is_active", True),
        "blog_count": blog_count,
        "created_at": cat["created_at"],
        "updated_at": cat["updated_at"],
    }


# ─── CREATE CATEGORY ─────────────────────────────────────────────────────────

@router.post(
    "/",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new category"
)
async def create_category(category: CategoryCreate):
    """
    Create a new blog category.
    - **name**: Category name (required, must be unique)
    - **description**: Short description (optional)
    - **slug**: URL slug (auto-generated from name if not provided)
    - **is_active**: Active status (default: True)
    """
    # Check if name already exists
    existing = await category_collection.find_one(
        {"name": {"$regex": f"^{re.escape(category.name)}$", "$options": "i"}}
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with name '{category.name}' already exists"
        )

    # Auto-generate slug if not provided
    slug = category.slug if category.slug else generate_slug(category.name)

    # Check slug uniqueness
    existing_slug = await category_collection.find_one({"slug": slug})
    if existing_slug:
        slug = f"{slug}-{int(datetime.now().timestamp())}"

    now = datetime.now(timezone.utc)
    category_data = {
        "name": category.name,
        "description": category.description,
        "slug": slug,
        "is_active": category.is_active,
        "created_at": now,
        "updated_at": now,
    }

    result = await category_collection.insert_one(category_data)
    return {
        "message": "Category created successfully",
        "id": str(result.inserted_id)
    }


# ─── GET ALL CATEGORIES ──────────────────────────────────────────────────────

@router.get(
    "/",
    response_model=CategoryListResponse,
    summary="Get all categories"
)
async def get_all_categories(
    is_active: bool = Query(default=None, description="Filter by active status"),
    search: str = Query(default=None, description="Search by category name"),
):
    """
    Retrieve all categories. Optionally filter by active status or search by name.
    Each category includes a **blog_count** showing how many blogs belong to it.
    """
    query = {}

    if is_active is not None:
        query["is_active"] = is_active

    if search:
        query["name"] = {"$regex": search, "$options": "i"}

    total = await category_collection.count_documents(query)
    categories_cursor = category_collection.find(query).sort("name", 1)
    categories = await categories_cursor.to_list(length=None)

    # Get blog count for each category
    result = []
    for cat in categories:
        count = await blog_collection.count_documents({"category_id": str(cat["_id"])})
        result.append(category_serializer(cat, count))

    return {"total": total, "categories": result}


# ─── GET SINGLE CATEGORY BY ID ───────────────────────────────────────────────

@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Get a single category by ID"
)
async def get_category(category_id: str):
    """
    Retrieve a single category by its ID, including its blog count.
    """
    obj_id = validate_object_id(category_id, "Category ID")
    cat = await category_collection.find_one({"_id": obj_id})

    if not cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID '{category_id}' not found"
        )

    count = await blog_collection.count_documents({"category_id": category_id})
    return category_serializer(cat, count)


# ─── GET CATEGORY BY SLUG ────────────────────────────────────────────────────

@router.get(
    "/slug/{slug}",
    response_model=CategoryResponse,
    summary="Get a category by slug"
)
async def get_category_by_slug(slug: str):
    """
    Retrieve a single category by its URL slug.
    Useful for frontend routing like `/category/technology`.
    """
    cat = await category_collection.find_one({"slug": slug})

    if not cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with slug '{slug}' not found"
        )

    count = await blog_collection.count_documents({"category_id": str(cat["_id"])})
    return category_serializer(cat, count)


# ─── GET BLOGS BY CATEGORY ───────────────────────────────────────────────────

@router.get(
    "/{category_id}/blogs",
    summary="Get all blogs under a category"
)
async def get_blogs_by_category(
    category_id: str,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    is_published: bool = Query(default=None, description="Filter by publish status"),
):
    """
    Get all blog posts that belong to a specific category.
    Supports pagination and publish status filter.
    """
    validate_object_id(category_id, "Category ID")

    # Check category exists
    cat = await category_collection.find_one({"_id": ObjectId(category_id)})
    if not cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID '{category_id}' not found"
        )

    query = {"category_id": category_id}
    if is_published is not None:
        query["is_published"] = is_published

    skip = (page - 1) * limit
    total = await blog_collection.count_documents(query)
    blogs_cursor = blog_collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
    blogs = await blogs_cursor.to_list(length=limit)

    blogs_list = []
    for b in blogs:
        blogs_list.append({
            "id": str(b["_id"]),
            "title": b["title"],
            "content": b["content"][:200] + "..." if len(b.get("content", "")) > 200 else b.get("content", ""),
            "author": b["author"],
            "tags": b.get("tags", []),
            "is_published": b.get("is_published", False),
            "category_id": b.get("category_id"),
            "category_name": b.get("category_name"),
            "created_at": b["created_at"],
            "updated_at": b["updated_at"],
        })

    return {
        "category_id": category_id,
        "category_name": cat["name"],
        "total": total,
        "page": page,
        "limit": limit,
        "blogs": blogs_list
    }


# ─── UPDATE CATEGORY ─────────────────────────────────────────────────────────

@router.put(
    "/{category_id}",
    response_model=MessageResponse,
    summary="Update a category"
)
async def update_category(category_id: str, category: CategoryUpdate):
    """
    Update an existing category. Only provided fields will be updated.
    - Slug is auto-regenerated if name is updated and no new slug is given.
    """
    obj_id = validate_object_id(category_id, "Category ID")

    existing = await category_collection.find_one({"_id": obj_id})
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID '{category_id}' not found"
        )

    update_data = {k: v for k, v in category.model_dump().items() if v is not None}

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update"
        )

    # Check name uniqueness if name is being updated
    if "name" in update_data:
        name_exists = await category_collection.find_one({
            "name": {"$regex": f"^{re.escape(update_data['name'])}$", "$options": "i"},
            "_id": {"$ne": obj_id}
        })
        if name_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category with name '{update_data['name']}' already exists"
            )
        # Auto regenerate slug if name changed and no slug provided
        if "slug" not in update_data:
            update_data["slug"] = generate_slug(update_data["name"])

    update_data["updated_at"] = datetime.now(timezone.utc)

    await category_collection.update_one({"_id": obj_id}, {"$set": update_data})

    # If name changed, update all blogs with new category name
    if "name" in update_data:
        await blog_collection.update_many(
            {"category_id": category_id},
            {"$set": {"category_name": update_data["name"]}}
        )

    return {"message": "Category updated successfully", "id": category_id}


# ─── DELETE CATEGORY ─────────────────────────────────────────────────────────

@router.delete(
    "/{category_id}",
    response_model=MessageResponse,
    summary="Delete a category"
)
async def delete_category(
    category_id: str,
    force: bool = Query(default=False, description="Force delete even if blogs are linked")
):
    """
    Delete a category by ID.
    - If blogs are linked to this category, use **force=true** to delete anyway.
    - Without force, deletion is blocked if blogs exist under this category.
    - On force delete, linked blogs will have their category cleared.
    """
    obj_id = validate_object_id(category_id, "Category ID")

    existing = await category_collection.find_one({"_id": obj_id})
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID '{category_id}' not found"
        )

    # Check if any blogs are linked
    blog_count = await blog_collection.count_documents({"category_id": category_id})

    if blog_count > 0 and not force:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete — {blog_count} blog(s) are linked to this category. "
                   f"Use ?force=true to delete anyway, or reassign blogs first."
        )

    # If force delete, clear category from linked blogs
    if blog_count > 0 and force:
        await blog_collection.update_many(
            {"category_id": category_id},
            {"$set": {"category_id": None, "category_name": None}}
        )

    await category_collection.delete_one({"_id": obj_id})
    return {
        "message": f"Category deleted successfully"
                   + (f" ({blog_count} blog(s) unlinked)" if force and blog_count > 0 else ""),
        "id": category_id
    }
