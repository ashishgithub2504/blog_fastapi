import asyncio
import re
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from passlib.context import CryptContext

# ─── Config ──────────────────────────────────────────────────────────────────
MONGODB_URL   = "mongodb://localhost:27017"
DATABASE_NAME = "blogdb"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password):
    return pwd_context.hash(password)

def generate_slug(name):
    slug = name.lower().strip()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_]+', '-', slug)
    return slug

# ─── Initial Categories ───────────────────────────────────────────────────────
CATEGORIES = [
    {"name": "Technology",    "description": "Articles about tech, programming and software development", "slug": "technology",    "is_active": True},
    {"name": "Career",        "description": "Tips and advice for building a successful career in tech",  "slug": "career",        "is_active": True},
    {"name": "Python",        "description": "Python programming tutorials, tips and best practices",     "slug": "python",        "is_active": True},
    {"name": "JavaScript",    "description": "JavaScript, React, Angular and frontend development",       "slug": "javascript",    "is_active": True},
    {"name": "Database",      "description": "MongoDB, PostgreSQL and database design guides",            "slug": "database",      "is_active": True},
    {"name": "Security",      "description": "API security, JWT, authentication and best practices",      "slug": "security",      "is_active": True},
    {"name": "Beginners",     "description": "Easy to follow guides for beginners in tech",               "slug": "beginners",     "is_active": True},
    {"name": "Uncategorized", "description": "General articles that do not fit a specific category",      "slug": "uncategorized", "is_active": True},
]

# ─── Initial Users ────────────────────────────────────────────────────────────
USERS = [
    {"full_name": "Admin User", "email": "admin@blogpress.com", "password": hash_password("Admin@123"), "is_active": True},
    {"full_name": "John Doe",   "email": "john@blogpress.com",  "password": hash_password("John@123"),  "is_active": True},
    {"full_name": "Jane Smith", "email": "jane@blogpress.com",  "password": hash_password("Jane@123"),  "is_active": True},
]

# ─── Blog data (category_name used to link) ───────────────────────────────────
BLOGS_RAW = [
    {
        "title": "Getting Started with FastAPI and MongoDB",
        "content": """FastAPI is one of the most exciting Python web frameworks to emerge in recent years.
It is built on top of Starlette and Pydantic, giving developers an incredibly fast framework for building APIs.

Why FastAPI?
- Automatic interactive API documentation (Swagger UI and ReDoc)
- Type hints for automatic validation
- Asynchronous support out of the box
- Blazing fast performance

Setting up the project:
Install the required packages using pip install fastapi motor uvicorn pydantic.
Then create your main.py and start building your endpoints.

Conclusion:
FastAPI + MongoDB is a powerful combination for building modern, scalable APIs.""",
        "author": "Admin User", "email": "admin@blogpress.com",
        "tags": ["fastapi", "mongodb", "python"], "category": "Technology", "is_published": True,
    },
    {
        "title": "React.js Best Practices for 2024",
        "content": """React.js continues to dominate the frontend landscape in 2024.

Key Best Practices:
1. Use Functional Components and Hooks
2. Context API for Global State
3. Code Splitting with React.lazy
4. Custom Hooks for reusable logic
5. Proper Error Boundaries

By following these practices, your React applications will be more performant and maintainable.""",
        "author": "John Doe", "email": "john@blogpress.com",
        "tags": ["react", "javascript", "frontend"], "category": "JavaScript", "is_published": True,
    },
    {
        "title": "JWT Authentication Explained Simply",
        "content": """JSON Web Tokens (JWT) are the standard way to handle authentication in modern web applications.

What is a JWT?
A JWT consists of three parts:
1. Header - Token type and hashing algorithm
2. Payload - Claims (user data, expiry, etc.)
3. Signature - Verifies the token hasn't been tampered with

Access Token vs Refresh Token:
- Access Token: Short-lived (30 minutes), used for API calls
- Refresh Token: Long-lived (7 days), used to get new access tokens

Security Best Practices:
- Always use HTTPS in production
- Keep access tokens short-lived
- Implement token rotation for refresh tokens""",
        "author": "Jane Smith", "email": "jane@blogpress.com",
        "tags": ["jwt", "authentication", "security"], "category": "Security", "is_published": True,
    },
    {
        "title": "Python for Frontend Developers — A Beginner's Guide",
        "content": """If you are a frontend developer looking to expand your skills, Python is the perfect language to learn.

Key Differences to Note:
- Python uses indentation instead of curly braces
- No semicolons at end of lines
- Type hints are optional but recommended

Your First Python API:
from fastapi import FastAPI
app = FastAPI()

@app.get('/hello')
def hello():
    return {'message': 'Hello from Python!'}

The Full Stack Dream:
React (Frontend) + FastAPI (Backend) + MongoDB (Database)
This combination is in very high demand in the job market.""",
        "author": "Admin User", "email": "admin@blogpress.com",
        "tags": ["python", "beginners", "fullstack"], "category": "Beginners", "is_published": True,
    },
    {
        "title": "MongoDB vs PostgreSQL — Which Should You Choose?",
        "content": """One of the most common questions developers face is whether to use SQL or NoSQL.

MongoDB (NoSQL):
- Stores data as flexible JSON-like documents
- Great for unstructured or frequently changing data
- Perfect for blogs, catalogs, user profiles

PostgreSQL (SQL):
- Stores data in structured tables with fixed schemas
- Great for relational data with complex joins
- Better for financial and critical data

For Our Blog App:
MongoDB is the perfect choice because blog posts are document-oriented
and the schema can vary over time.""",
        "author": "John Doe", "email": "john@blogpress.com",
        "tags": ["mongodb", "postgresql", "database"], "category": "Database", "is_published": True,
    },
    {
        "title": "How to Build a Successful Tech Career at Any Age",
        "content": """The tech industry is one of the few fields where your skills matter more than your age.

Your Experience is Your Superpower:
- Problem-solving mindset
- Communication skills
- Understanding of business requirements
- Team collaboration experience

Skills That Are Always in Demand:
1. Frontend: React.js, Angular, TypeScript
2. Backend: Python (FastAPI/Django), Node.js
3. Database: MongoDB, PostgreSQL
4. Cloud: AWS, Azure

Your Action Plan:
Month 1-2: Master one modern framework deeply
Month 3-4: Build 2-3 portfolio projects
Month 5-6: Apply to jobs and prepare for interviews""",
        "author": "Jane Smith", "email": "jane@blogpress.com",
        "tags": ["career", "tech", "motivation"], "category": "Career", "is_published": True,
    },
    {
        "title": "Understanding Async/Await in Python — Draft",
        "content": "This is a draft post about async/await patterns in Python. Coming soon: Full tutorial with examples...",
        "author": "Admin User", "email": "admin@blogpress.com",
        "tags": ["python", "async"], "category": "Python", "is_published": False,
    },
]

# ─── Initial Likes Data ───────────────────────────────────────────────────────
# Format: blog_index (0-based), user_email, action
LIKES_RAW = [
    # Blog 0 — Getting Started with FastAPI
    {"blog_index": 0, "email": "john@blogpress.com",  "action": "like"},
    {"blog_index": 0, "email": "jane@blogpress.com",  "action": "like"},

    # Blog 1 — React.js Best Practices
    {"blog_index": 1, "email": "admin@blogpress.com", "action": "like"},
    {"blog_index": 1, "email": "jane@blogpress.com",  "action": "like"},

    # Blog 2 — JWT Authentication
    {"blog_index": 2, "email": "admin@blogpress.com", "action": "like"},
    {"blog_index": 2, "email": "john@blogpress.com",  "action": "dislike"},

    # Blog 3 — Python for Frontend Devs
    {"blog_index": 3, "email": "john@blogpress.com",  "action": "like"},
    {"blog_index": 3, "email": "jane@blogpress.com",  "action": "like"},

    # Blog 4 — MongoDB vs PostgreSQL
    {"blog_index": 4, "email": "admin@blogpress.com", "action": "like"},
    {"blog_index": 4, "email": "jane@blogpress.com",  "action": "dislike"},

    # Blog 5 — Tech Career
    {"blog_index": 5, "email": "admin@blogpress.com", "action": "like"},
    {"blog_index": 5, "email": "john@blogpress.com",  "action": "like"},
]


# ─── Main Setup ───────────────────────────────────────────────────────────────
async def setup_database():
    print("\n" + "="*55)
    print("   BlogPress — MongoDB Database Setup v4")
    print("="*55)

    client = AsyncIOMotorClient(MONGODB_URL)
    db     = client[DATABASE_NAME]

    # ── Drop existing collections ─────────────────────────────
    print("\n🗑️  Clearing existing data...")
    await db.users.drop()
    await db.blogs.drop()
    await db.categories.drop()
    await db.likes.drop()
    print("   ✅ Old data cleared")

    # ── Create indexes ────────────────────────────────────────
    print("\n📌 Creating indexes...")
    await db.users.create_index("email", unique=True)
    await db.categories.create_index("name", unique=True)
    await db.categories.create_index("slug", unique=True)
    await db.blogs.create_index("is_published")
    await db.blogs.create_index("category_id")
    await db.blogs.create_index("created_by_email")
    await db.blogs.create_index("created_at")
    await db.blogs.create_index([("title", "text"), ("content", "text"), ("tags", "text")])
    # Likes indexes — unique per user per blog, fast lookup
    await db.likes.create_index([("blog_id", 1), ("user_id", 1)], unique=True)
    await db.likes.create_index([("blog_id", 1), ("action",  1)])
    await db.likes.create_index([("user_id", 1), ("action",  1)])
    print("   ✅ Indexes created")

    now = datetime.now(timezone.utc)

    # ── Insert categories ─────────────────────────────────────
    print("\n📂 Creating categories...")
    cats_data  = [{**c, "created_at": now, "updated_at": now} for c in CATEGORIES]
    cat_result = await db.categories.insert_many(cats_data)
    cat_map    = {CATEGORIES[i]["name"]: str(cat_result.inserted_ids[i]) for i in range(len(CATEGORIES))}
    print(f"   ✅ {len(cats_data)} categories created")

    # ── Insert users ──────────────────────────────────────────
    print("\n👤 Creating users...")
    users_data  = [{**u, "created_at": now, "updated_at": now} for u in USERS]
    user_result = await db.users.insert_many(users_data)
    email_to_id = {USERS[i]["email"]: str(user_result.inserted_ids[i]) for i in range(len(USERS))}
    print(f"   ✅ {len(users_data)} users created")

    # ── Insert blogs ──────────────────────────────────────────
    print("\n📝 Creating blog posts...")
    blogs_data = []
    for b in BLOGS_RAW:
        cat_name = b["category"]
        blogs_data.append({
            "title":            b["title"],
            "content":          b["content"],
            "author":           b["author"],
            "tags":             b["tags"],
            "is_published":     b["is_published"],
            "category_id":      cat_map.get(cat_name, ""),
            "category_name":    cat_name,
            "created_by":       email_to_id.get(b["email"], ""),
            "created_by_email": b["email"],
            "created_at":       now,
            "updated_at":       now,
        })
    blog_result = await db.blogs.insert_many(blogs_data)
    blog_ids    = [str(bid) for bid in blog_result.inserted_ids]
    print(f"   ✅ {len(blogs_data)} blogs created")

    # ── Insert likes / dislikes ───────────────────────────────
    print("\n👍 Creating like/dislike reactions...")
    likes_data = []
    for like in LIKES_RAW:
        blog_id = blog_ids[like["blog_index"]]
        user_id = email_to_id.get(like["email"], "")
        likes_data.append({
            "blog_id":    blog_id,
            "user_id":    user_id,
            "user_email": like["email"],
            "action":     like["action"],
            "created_at": now,
            "updated_at": now,
        })
    await db.likes.insert_many(likes_data)
    total_likes    = sum(1 for l in LIKES_RAW if l["action"] == "like")
    total_dislikes = sum(1 for l in LIKES_RAW if l["action"] == "dislike")
    print(f"   ✅ {len(likes_data)} reactions created  (👍 {total_likes} likes · 👎 {total_dislikes} dislikes)")

    # ── Summary ───────────────────────────────────────────────
    u     = await db.users.count_documents({})
    b     = await db.blogs.count_documents({})
    c     = await db.categories.count_documents({})
    pub   = await db.blogs.count_documents({"is_published": True})
    draft = await db.blogs.count_documents({"is_published": False})
    lk    = await db.likes.count_documents({"action": "like"})
    dlk   = await db.likes.count_documents({"action": "dislike"})

    print("\n" + "="*55)
    print("   ✅ Database setup complete!")
    print("="*55)
    print(f"\n📊 Summary:")
    print(f"   📂 Categories  : {c}")
    print(f"   👤 Users       : {u}")
    print(f"   📝 Blogs       : {b}  (Published: {pub}, Drafts: {draft})")
    print(f"   👍 Likes       : {lk}")
    print(f"   👎 Dislikes    : {dlk}")

    print("\n🔑 Login Credentials:")
    print("   ┌──────────────────────────────────────────┐")
    print("   │  Email                   │  Password      │")
    print("   ├──────────────────────────────────────────┤")
    print("   │  admin@blogpress.com     │  Admin@123     │")
    print("   │  john@blogpress.com      │  John@123      │")
    print("   │  jane@blogpress.com      │  Jane@123      │")
    print("   └──────────────────────────────────────────┘")

    print("\n📂 Categories Created:")
    for cat in CATEGORIES:
        print(f"   • {cat['name']:15s} → /api/v1/categories/slug/{cat['slug']}")

    print("\n👍 Sample Reactions Seeded:")
    for like in LIKES_RAW:
        icon  = "👍" if like["action"] == "like" else "👎"
        title = BLOGS_RAW[like["blog_index"]]["title"][:40]
        print(f"   {icon}  {like['email']:28s} → {title}")

    print("\n🚀 Now run: python main.py")
    print("📖 API Docs: http://localhost:8000/docs\n")

    client.close()


if __name__ == "__main__":
    asyncio.run(setup_database())