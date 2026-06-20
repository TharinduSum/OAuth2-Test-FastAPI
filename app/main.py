"""
main.py — FastAPI + OAuth2 learning project
============================================

Run with:
    uvicorn app.main:app --reload

Then open: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, users, items

# ── App factory ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="FastAPI OAuth2 Demo",
    description=(
        "A learning project demonstrating **OAuth2 Password Flow** with "
        "JWT Bearer tokens.\n\n"
        "## How to try it out\n"
        "1. Click **Authorize** (top-right) and log in with `alice / secret123`.\n"
        "2. Explore the protected `/users` and `/items` endpoints.\n"
        "3. Register a new account via `POST /register`.\n"
    ),
    version="1.0.0",
    contact={"name": "Learning Project"},
    license_info={"name": "MIT"},
)

# CORS — allow all origins in development; restrict in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(items.router)


# ── Root ──────────────────────────────────────────────────────────────────────

@app.get("/", tags=["root"])
async def root():
    """Health-check / welcome endpoint (public)."""
    return {
        "message": "FastAPI OAuth2 Demo is running 🚀",
        "docs": "/docs",
        "redoc": "/redoc",
    }
