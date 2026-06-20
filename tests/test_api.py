"""
tests/test_api.py — Integration tests for the OAuth2 API

Run with:
    pip install httpx pytest
    pytest tests/ -v
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# ── Helpers ───────────────────────────────────────────────────────────────────

def login(username: str, password: str) -> str:
    """Log in and return a Bearer token string."""
    resp = client.post("/token", data={"username": username, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ── Auth tests ────────────────────────────────────────────────────────────────

def test_root():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "message" in resp.json()


def test_login_success():
    resp = client.post("/token", data={"username": "alice", "password": "secret123"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert "access_token" in body


def test_login_wrong_password():
    resp = client.post("/token", data={"username": "alice", "password": "wrong"})
    assert resp.status_code == 401


def test_login_unknown_user():
    resp = client.post("/token", data={"username": "ghost", "password": "x"})
    assert resp.status_code == 401


def test_register_and_login():
    resp = client.post(
        "/register",
        json={
            "username": "charlie",
            "email": "charlie@example.com",
            "full_name": "Charlie Chaplin",
            "password": "chaplin42",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["username"] == "charlie"

    # New user can now log in
    token = login("charlie", "chaplin42")
    assert token


def test_register_duplicate_username():
    client.post(
        "/register",
        json={"username": "dup", "email": "d@d.com", "full_name": "D", "password": "p"},
    )
    resp = client.post(
        "/register",
        json={"username": "dup", "email": "d2@d.com", "full_name": "D2", "password": "p2"},
    )
    assert resp.status_code == 409


# ── User endpoint tests ───────────────────────────────────────────────────────

def test_get_me():
    token = login("alice", "secret123")
    resp = client.get("/users/me", headers=auth_headers(token))
    assert resp.status_code == 200
    assert resp.json()["username"] == "alice"


def test_get_me_unauthenticated():
    resp = client.get("/users/me")
    assert resp.status_code == 401


def test_disabled_user_blocked():
    token = login("bob", "builder99")
    resp = client.get("/users/me", headers=auth_headers(token))
    assert resp.status_code == 400  # inactive user


def test_list_users():
    token = login("alice", "secret123")
    resp = client.get("/users/", headers=auth_headers(token))
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_get_user_by_username():
    token = login("alice", "secret123")
    resp = client.get("/users/alice", headers=auth_headers(token))
    assert resp.status_code == 200
    assert resp.json()["username"] == "alice"


def test_get_nonexistent_user():
    token = login("alice", "secret123")
    resp = client.get("/users/nobody", headers=auth_headers(token))
    assert resp.status_code == 404


# ── Item endpoint tests ───────────────────────────────────────────────────────

def test_list_items():
    token = login("alice", "secret123")
    resp = client.get("/items/", headers=auth_headers(token))
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_create_item():
    token = login("alice", "secret123")
    resp = client.post(
        "/items/",
        json={"title": "Test Item", "description": "Created in test"},
        headers=auth_headers(token),
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == "Test Item"
    assert body["owner"] == "alice"


def test_delete_own_item():
    token = login("alice", "secret123")
    # create an item
    item = client.post(
        "/items/",
        json={"title": "To Delete"},
        headers=auth_headers(token),
    ).json()
    # delete it
    resp = client.delete(f"/items/{item['id']}", headers=auth_headers(token))
    assert resp.status_code == 204


def test_delete_others_item_forbidden():
    alice_token = login("alice", "secret123")

    # Register a third user to avoid state pollution
    client.post(
        "/register",
        json={"username": "dave", "email": "d@e.com", "full_name": "Dave", "password": "dave123"},
    )
    dave_token = login("dave", "dave123")

    # Alice creates an item
    item = client.post(
        "/items/",
        json={"title": "Alice's secret"},
        headers=auth_headers(alice_token),
    ).json()

    # Dave tries to delete it → 403
    resp = client.delete(f"/items/{item['id']}", headers=auth_headers(dave_token))
    assert resp.status_code == 403


def test_invalid_token_rejected():
    resp = client.get("/items/", headers={"Authorization": "Bearer totally.fake.token"})
    assert resp.status_code == 401
