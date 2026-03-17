from fastapi import APIRouter, HTTPException, Query, Depends, status
from bson import ObjectId
from bson.errors import InvalidId
from datetime import datetime, timezone

from database import blog_collection, user_collection
from schemas import BlogCreate, BlogUpdate, BlogResponse, BlogListResponse, MessageResponse
from serializers import blog_serializer, blogs_serializer
from security import get_current_active_user
from userserialize import users_serialize

router = APIRouter(prefix="/blogs", tags=["Blogs"])


# ─── Helper ──────────────────────────────────────────────────────────────────

def validate_object_id(blog_id: str):
    try:
        return ObjectId(blog_id)
    except (InvalidId, Exception):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid blog ID format: '{blog_id}'"
        )


# ─── CREATE (Protected) ──────────────────────────────────────────────────────

@router.post(
    "/",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new blog post 🔒 (Login Required)"
)
async def create_blog(
    blog: BlogCreate,
    current_user=Depends(get_current_active_user)
):
    """
    **Requires Authentication** — Create a new blog post.
    The blog will be linked to the currently logged-in user.
    """
    now = datetime.now(timezone.utc)

    blog_data = {
        "title": blog.title,
        "content": blog.content,
        "author": blog.author,
        "tags": blog.tags or [],
        "is_published": blog.is_published,
        "created_by": str(current_user["_id"]),
        "created_by_email": current_user["email"],
        "created_at": now,
        "updated_at": now,
    }

    result = await blog_collection.insert_one(blog_data)
    return {"message": "Blog created successfully", "id": str(result.inserted_id)}


# ─── READ ALL (Public) ───────────────────────────────────────────────────────

@router.get(
    "/",
    response_model=BlogListResponse,
    summary="Get all blog posts (Public)"
)
async def get_all_blogs(
    page: int = Query(default=1, ge=1, description="Page number"),
    limit: int = Query(default=10, ge=1, le=100, description="Items per page"),
    is_published: bool = Query(default=None, description="Filter by publish status"),
    author: str = Query(default=None, description="Filter by author name"),
):
    """Public endpoint — No authentication required."""
    query = {}
    if is_published is not None:
        query["is_published"] = is_published
    if author:
        query["author"] = {"$regex": author, "$options": "i"}

    skip = (page - 1) * limit
    total = await blog_collection.count_documents(query)
    blogs_cursor = blog_collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
    blogs = await blogs_cursor.to_list(length=limit)

    return {"total": total, "page": page, "limit": limit, "blogs": blogs_serializer(blogs)}

@router.get(
    "/category",
)
async def get_blog_list(
    page: int = Query(default=1, ge=1, description="Page number"),
    limit: int = Query(default=10, ge=1, le=100, description="Items per page"),
    is_active: bool = Query(default=True, description="Filter by Active status"),
    slug = Query(description="filter by slug value"),
):
    """Public endpoint — No authentication required."""
    query = {}
    if slug is not None:
        query['category_name'] = slug.capitalize()
    skip = (page - 1) * limit
    total = await blog_collection.count_documents(query)
    blog_cursor =  blog_collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
    users = await blog_cursor.to_list(length=limit)
    # return users
    return {"total": total, "page": page, "limit": limit, "blogs": blogs_serializer(users) } 
    

@router.get(
    "/userlist",
    # response_model=BlogListResponse,
    summary="Get all blog posts (Public)"
)
async def get_user_list(
    page: int = Query(default=1, ge=1, description="Page number"),
    limit: int = Query(default=10, ge=1, le=100, description="Items per page"),
    is_active: bool = Query(default=True, description="Filter by Active status"),
    # author: str = Query(default=None, description="Filter by author name")
):
    """Public endpoint — No authentication required."""
    query = {}
    if is_active is not None:
        query["is_active"] = is_active
    # if author:
    #     query["author"] = {"$regex": author, "$options": "i"}
    # total = await user_collection.count_documents(query)
    skip = (page - 1) * limit
    total = await user_collection.count_documents(query)
    user_cursor =  user_collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
    users = await user_cursor.to_list(length=limit)
    return {"total": total, "page": page, "limit": limit, "users": users_serialize(users)} 
    # return {"total": total, "page": page, "limit": limit, "blogs":blogs}

    # users = await blog_collection.find(query)
    # user_list = users.to_list(length=limit)
    # return {"total": 8, "users": user_list}

# ─── READ ONE (Public) ───────────────────────────────────────────────────────

@router.get(
    "/{blog_id}",
    response_model=BlogResponse,
    summary="Get a single blog post (Public)"
)
async def get_blog(blog_id: str):
    """Public endpoint — No authentication required."""
    obj_id = validate_object_id(blog_id)
    blog = await blog_collection.find_one({"_id": obj_id})

    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Blog with ID '{blog_id}' not found"
        )

    return blog_serializer(blog)


# ─── UPDATE (Protected) ──────────────────────────────────────────────────────

@router.put(
    "/{blog_id}",
    response_model=MessageResponse,
    summary="Update a blog post 🔒 (Login Required)"
)
async def update_blog(
    blog_id: str,
    blog: BlogUpdate,
    current_user=Depends(get_current_active_user)
):
    """
    **Requires Authentication** — Update an existing blog post.
    Only the creator of the blog can update it.
    """
    obj_id = validate_object_id(blog_id)

    existing = await blog_collection.find_one({"_id": obj_id})
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog not found")

    # Only creator can update
    if existing.get("created_by") != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to update this blog"
        )

    update_data = {k: v for k, v in blog.model_dump().items() if v is not None}

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update"
        )

    update_data["updated_at"] = datetime.now(timezone.utc)
    await blog_collection.update_one({"_id": obj_id}, {"$set": update_data})

    return {"message": "Blog updated successfully", "id": blog_id}


# ─── DELETE (Protected) ──────────────────────────────────────────────────────

@router.delete(
    "/{blog_id}",
    response_model=MessageResponse,
    summary="Delete a blog post 🔒 (Login Required)"
)
async def delete_blog(
    blog_id: str,
    current_user=Depends(get_current_active_user)
):
    """
    **Requires Authentication** — Delete a blog post.
    Only the creator of the blog can delete it.
    """
    obj_id = validate_object_id(blog_id)

    existing = await blog_collection.find_one({"_id": obj_id})
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog not found")

    if existing.get("created_by") != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to delete this blog"
        )

    await blog_collection.delete_one({"_id": obj_id})
    return {"message": "Blog deleted successfully", "id": blog_id}


# ─── SEARCH (Public) ─────────────────────────────────────────────────────────

@router.get(
    "/search/query",
    response_model=BlogListResponse,
    summary="Search blogs by title, content or tags (Public)"
)
async def search_blogs(
    q: str = Query(..., min_length=2, description="Search keyword"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
):
    """Public endpoint — Search blogs by keyword."""
    query = {
        "$or": [
            {"title": {"$regex": q, "$options": "i"}},
            {"content": {"$regex": q, "$options": "i"}},
            {"tags": {"$regex": q, "$options": "i"}},
        ]
    }

    skip = (page - 1) * limit
    total = await blog_collection.count_documents(query)
    blogs_cursor = blog_collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
    blogs = await blogs_cursor.to_list(length=limit)

    return {"total": total, "page": page, "limit": limit, "blogs": blogs_serializer(blogs)}


# ─── MY BLOGS (Protected) ────────────────────────────────────────────────────

@router.get(
    "/my/blogs",
    response_model=BlogListResponse,
    summary="Get blogs created by logged-in user 🔒 (Login Required)"
)
async def get_my_blogs(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    current_user=Depends(get_current_active_user)
):
    """
    **Requires Authentication** — Returns all blogs created by the current user.
    """
    query = {"created_by": str(current_user["_id"])}
    skip = (page - 1) * limit

    total = await blog_collection.count_documents(query)
    blogs_cursor = blog_collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
    blogs = await blogs_cursor.to_list(length=limit)

    return {"total": total, "page": page, "limit": limit, "blogs": blogs_serializer(blogs)}

