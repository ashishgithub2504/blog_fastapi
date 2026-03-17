# 📝 Blog API — FastAPI + MongoDB + JWT Auth

A complete, production-ready REST API for Blog management with JWT authentication.

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Edit `.env` file:
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=blogdb
SECRET_KEY=your_super_secret_key_change_this_in_production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### 3. Run the Server
```bash
python main.py
# OR
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Open API Docs
- Swagger UI → http://localhost:8000/docs
- ReDoc      → http://localhost:8000/redoc

---

## 📁 Project Structure

```
blog-api/
├── main.py            # FastAPI app entry point
├── database.py        # MongoDB connection
├── schemas.py         # Pydantic request/response models
├── serializers.py     # MongoDB document serializers
├── security.py        # JWT & password hashing
├── auth_routes.py     # Auth endpoints (register/login)
├── routes.py          # Blog CRUD endpoints
├── requirements.txt   # Python dependencies
├── .env               # Environment variables
└── README.md
```

---

## 🔗 API Endpoints

### 🔐 Auth Endpoints (No Token Required)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/auth/register` | Register new user |
| `POST` | `/api/v1/auth/login` | Login & get tokens |
| `POST` | `/api/v1/auth/refresh` | Refresh access token |

### 👤 User Endpoints (Token Required)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/v1/auth/me` | Get my profile |
| `PUT`  | `/api/v1/auth/change-password` | Change password |
| `DELETE` | `/api/v1/auth/deactivate` | Deactivate account |

### 📝 Blog Endpoints
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET`    | `/api/v1/blogs/` | ❌ Public | Get all blogs |
| `GET`    | `/api/v1/blogs/{id}` | ❌ Public | Get blog by ID |
| `GET`    | `/api/v1/blogs/search/query?q=` | ❌ Public | Search blogs |
| `POST`   | `/api/v1/blogs/` | 🔒 Required | Create blog |
| `PUT`    | `/api/v1/blogs/{id}` | 🔒 Required | Update blog |
| `DELETE` | `/api/v1/blogs/{id}` | 🔒 Required | Delete blog |
| `GET`    | `/api/v1/blogs/my/blogs` | 🔒 Required | My blogs |

---

## 🔐 Authentication Flow

```
1. Register   →  POST /api/v1/auth/register
2. Login      →  POST /api/v1/auth/login  →  Get access_token + refresh_token
3. Use API    →  Add Header: Authorization: Bearer <access_token>
4. Refresh    →  POST /api/v1/auth/refresh  (when access_token expires)
```

---

## 📦 Request Examples

### Register
```json
POST /api/v1/auth/register
{
  "full_name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword123"
}
```

### Login
```json
POST /api/v1/auth/login
{
  "email": "john@example.com",
  "password": "securepassword123"
}
```
Response:
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Create Blog (with token)
```
Authorization: Bearer eyJ...
POST /api/v1/blogs/
{
  "title": "My First Blog",
  "content": "This is the content...",
  "author": "John Doe",
  "tags": ["python", "fastapi"],
  "is_published": true
}
```

---

## 🛠️ Tech Stack
- **FastAPI** — Web framework
- **Motor** — Async MongoDB driver
- **Pydantic** — Data validation
- **MongoDB** — Database
- **python-jose** — JWT tokens
- **passlib + bcrypt** — Password hashing
- **Uvicorn** — ASGI server
