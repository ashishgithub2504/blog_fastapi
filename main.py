from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import router as blog_router
from auth_routes import router as auth_router
from category_routes import router as category_router
from like_routes import router as like_router

# ─── App Setup ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="Blog API with JWT Auth",
    description="""
## 📝 Blog API — FastAPI + MongoDB + JWT Authentication

A production-ready REST API for managing blog posts with categories and authentication.

### 🔐 Authentication Flow:
1. **Register** → `POST /api/v1/auth/register`
2. **Login** → `POST /api/v1/auth/login` — Get `access_token` & `refresh_token`
3. **Use Token** → Add `Authorization: Bearer <access_token>` header
4. **Refresh** → `POST /api/v1/auth/refresh` when token expires

### 🌐 Public Endpoints (No Auth):
- GET all blogs, GET single blog, Search blogs
- ALL Category endpoints

### 🔒 Protected Endpoints (Auth Required):
- Create, Update, Delete blogs
- Get my blogs, Change password, View profile
    """,
    version="3.0.0",
)

# ─── CORS Middleware ─────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routes ──────────────────────────────────────────────────────────────────

app.include_router(auth_router, prefix="/api/v1")
app.include_router(category_router, prefix="/api/v1")
app.include_router(blog_router, prefix="/api/v1")
app.include_router(like_router, prefix="/api/v1")

# ─── Root ────────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    return {
        "message": "Welcome to Blog API v3 🚀",
        "docs": "/docs",
        "version": "3.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "message": "Blog API is running!"}


# ─── Run ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)