def blog_serializer(blog) -> dict:
    """Convert MongoDB document to dictionary"""
    return {
        "id": str(blog["_id"]),
        "title": blog["title"],
        "content": blog["content"],
        "author": blog["author"],
        "tags": blog.get("tags", []),
        "is_published": blog.get("is_published", False),
        "created_at": blog["created_at"],
        "updated_at": blog["updated_at"],
    }


def blogs_serializer(blogs) -> list:
    """Convert list of MongoDB documents to list of dictionaries"""
    return [blog_serializer(blog) for blog in blogs]
