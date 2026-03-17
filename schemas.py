from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime


# ─── Auth Schemas ────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=50)

    model_config = {
        "json_schema_extra": {
            "example": {
                "full_name": "John Doe",
                "email": "john@example.com",
                "password": "securepassword123"
            }
        }
    }


class UserLogin(BaseModel):
    email: EmailStr
    password: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "john@example.com",
                "password": "securepassword123"
            }
        }
    }


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: str
    full_name: str
    email: str
    is_active: bool
    created_at: datetime


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=6)


# ─── Blog Request Schemas ────────────────────────────────────────────────────

class BlogCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200, description="Blog title")
    content: str = Field(..., min_length=10, description="Blog content")
    author: str = Field(..., min_length=2, max_length=100, description="Author name")
    tags: Optional[List[str]] = Field(default=[], description="List of tags")
    is_published: Optional[bool] = Field(default=False, description="Publish status")
    category_id: Optional[str] = Field(None, description="Category ID")
    category_name: Optional[str] = Field(None, description="Category name")

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "Getting Started with FastAPI",
                "content": "FastAPI is a modern web framework for building APIs with Python...",
                "author": "John Doe",
                "tags": ["python", "fastapi", "backend"],
                "is_published": True,
                "category_id": "60d5ec49f1e4b2a5d4e8f123",
                "category_name": "Technology"
            }
        }
    }


class BlogUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    content: Optional[str] = Field(None, min_length=10)
    author: Optional[str] = Field(None, min_length=2, max_length=100)
    tags: Optional[List[str]] = None
    is_published: Optional[bool] = None
    category_id: Optional[str] = None
    category_name: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "Updated Blog Title",
                "content": "Updated blog content here...",
                "is_published": True,
                "category_id": "60d5ec49f1e4b2a5d4e8f123",
                "category_name": "Technology"
            }
        }
    }


# ─── Blog Response Schemas ───────────────────────────────────────────────────

class BlogResponse(BaseModel):
    id: str
    title: str
    content: str
    author: str
    tags: List[str]
    is_published: bool
    category_id: Optional[str] = None
    category_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class BlogListResponse(BaseModel):
    total: int
    page: int
    limit: int
    blogs: List[BlogResponse]


class MessageResponse(BaseModel):
    message: str
    id: Optional[str] = None


class UserListResponse(BaseModel):
    total: int
    users: List[UserResponse]


# ─── Category Schemas ────────────────────────────────────────────────────────

class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, description="Category name")
    description: Optional[str] = Field(None, max_length=500, description="Category description")
    slug: Optional[str] = Field(None, max_length=120, description="URL friendly slug (auto-generated if not provided)")
    is_active: Optional[bool] = Field(default=True, description="Active status")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Technology",
                "description": "Articles about tech, programming and software",
                "slug": "technology",
                "is_active": True
            }
        }
    }


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    slug: Optional[str] = Field(None, max_length=120)
    is_active: Optional[bool] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Updated Category Name",
                "description": "Updated description",
                "is_active": True
            }
        }
    }

class LikeCreation(BaseModel):
    blog_id: str
    user_id: str
    user_email: str
    action: str

class CategoryResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    slug: str
    is_active: bool
    blog_count: int
    created_at: datetime
    updated_at: datetime


class CategoryListResponse(BaseModel):
    total: int
    categories: List[CategoryResponse]