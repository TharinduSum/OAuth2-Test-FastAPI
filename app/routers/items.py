"""
routers/items.py — A simple protected "items" resource

Demonstrates protecting a standard CRUD resource with OAuth2.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.models import UserInDB
from app.dependencies import get_active_user

router = APIRouter(prefix="/items", tags=["items"])


# ── Schema ───────────────────────────────────────────────────────────────────

class Item(BaseModel):
    id: int
    title: str
    description: str
    owner: str


class ItemCreate(BaseModel):
    title: str
    description: str = ""


# ── In-memory store ───────────────────────────────────────────────────────────

_items: dict[int, Item] = {
    1: Item(id=1, title="FastAPI", description="A modern web framework", owner="alice"),
    2: Item(id=2, title="OAuth2", description="Authorization framework", owner="alice"),
}
_next_id = 3


# ── Routes ────────────────────────────────────────────────────────────────────

@router.get("/", response_model=list[Item], summary="List all items")
async def list_items(_: UserInDB = Depends(get_active_user)):
    """Return all items. Requires authentication."""
    return list(_items.values())


@router.post(
    "/",
    response_model=Item,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new item",
)
async def create_item(
    item_in: ItemCreate,
    current_user: UserInDB = Depends(get_active_user),
):
    """
    Create an item owned by the authenticated user.
    The ``owner`` field is set automatically from the token — clients can't fake it.
    """
    global _next_id
    item = Item(
        id=_next_id,
        title=item_in.title,
        description=item_in.description,
        owner=current_user.username,
    )
    _items[_next_id] = item
    _next_id += 1
    return item


@router.get("/{item_id}", response_model=Item, summary="Get a single item")
async def get_item(item_id: int, _: UserInDB = Depends(get_active_user)):
    """Fetch one item by ID. Returns 404 if not found."""
    item = _items.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an item (owner only)",
)
async def delete_item(
    item_id: int,
    current_user: UserInDB = Depends(get_active_user),
):
    """
    Delete an item. Only the **owner** may delete their own items.

    Demonstrates object-level authorization (not just authentication).
    """
    item = _items.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item.owner != current_user.username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own items",
        )
    del _items[item_id]
