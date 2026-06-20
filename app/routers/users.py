"""
routers/users.py — Protected user endpoints

All routes here require a valid Bearer token.
"""

from fastapi import APIRouter, Depends, HTTPException, status

from app.models import UserPublic, UserInDB, FAKE_USERS_DB
from app.dependencies import get_active_user, get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/me",
    response_model=UserPublic,
    summary="Get your own profile",
)
async def read_own_profile(current_user: UserInDB = Depends(get_active_user)):
    """
    Return the profile of the **currently authenticated** user.

    Requires a valid, non-expired Bearer token.  
    Disabled accounts receive a 400 error.
    """
    return UserPublic(**current_user.model_dump())


@router.get(
    "/",
    response_model=list[UserPublic],
    summary="List all users (protected)",
)
async def list_users(_: UserInDB = Depends(get_active_user)):
    """
    Return all registered users.

    Only accessible to authenticated, active users.
    Passwords are never included in the response.
    """
    return [UserPublic(**u.model_dump()) for u in FAKE_USERS_DB.values()]


@router.get(
    "/{username}",
    response_model=UserPublic,
    summary="Get a user by username (protected)",
    responses={404: {"description": "User not found"}},
)
async def get_user_by_username(
    username: str,
    _: UserInDB = Depends(get_active_user),
):
    """
    Fetch any user's public profile by **username**.

    Requires authentication. Returns 404 if the user doesn't exist.
    """
    user = FAKE_USERS_DB.get(username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User '{username}' not found",
        )
    return UserPublic(**user.model_dump())
