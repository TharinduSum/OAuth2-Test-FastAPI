"""
routers/auth.py — Authentication endpoints

POST /token     → OAuth2 password flow, returns JWT
POST /register  → Create a new user account
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.security import verify_password, create_access_token
from app.models import Token, UserCreate, UserPublic, get_user, create_user, FAKE_USERS_DB

router = APIRouter(tags=["auth"])


@router.post(
    "/token",
    response_model=Token,
    summary="Login — obtain a Bearer token",
    responses={
        401: {"description": "Incorrect username or password"},
    },
)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Standard OAuth2 **Password Flow**.

    Send `username` and `password` as form fields.  
    On success you get back a **Bearer token** to use in subsequent requests.

    ```
    Authorization: Bearer <token>
    ```
    """
    user = get_user(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username})
    return Token(access_token=access_token)


@router.post(
    "/register",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
    responses={
        409: {"description": "Username already taken"},
    },
)
async def register(user_in: UserCreate):
    """
    Create a new account.

    - Passwords are **never stored in plain text** — bcrypt hashed immediately.
    - Returns the new user record (without the password).
    """
    if user_in.username in FAKE_USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Username '{user_in.username}' is already taken",
        )
    return create_user(user_in)
