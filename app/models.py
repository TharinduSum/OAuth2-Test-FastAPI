"""
models.py — Pydantic schemas + in-memory "database"

For learning purposes the "database" is a plain Python dict.
Swap it for SQLAlchemy / Tortoise ORM in a real project.
"""

from pydantic import BaseModel, EmailStr
from app.security import hash_password


# ── Pydantic models ───────────────────────────────────────────────────────────

class UserInDB(BaseModel):
    """Internal representation (includes the hashed password)."""
    username: str
    email: str
    full_name: str
    disabled: bool = False
    hashed_password: str


class UserPublic(BaseModel):
    """What we expose to the outside world (no password)."""
    username: str
    email: str
    full_name: str
    disabled: bool


class UserCreate(BaseModel):
    """Request body for POST /register."""
    username: str
    email: str
    full_name: str
    password: str


class Token(BaseModel):
    """Response body for POST /token."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Data decoded from the JWT."""
    username: str | None = None


# ── In-memory "database" ──────────────────────────────────────────────────────

FAKE_USERS_DB: dict[str, UserInDB] = {
    "alice": UserInDB(
        username="alice",
        email="alice@example.com",
        full_name="Alice Wonderland",
        hashed_password=hash_password("secret123"),
    ),
    "bob": UserInDB(
        username="bob",
        email="bob@example.com",
        full_name="Bob Builder",
        disabled=True,
        hashed_password=hash_password("builder99"),
    ),
}


def get_user(username: str) -> UserInDB | None:
    return FAKE_USERS_DB.get(username)


def create_user(user_in: UserCreate) -> UserPublic:
    user = UserInDB(
        username=user_in.username,
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=hash_password(user_in.password),
    )
    FAKE_USERS_DB[user.username] = user
    return UserPublic(**user.model_dump())
