# FastAPI OAuth2 Learning Project

A clean, well-commented REST API that demonstrates **OAuth2 Password Flow** with **JWT Bearer tokens** using FastAPI.

---

## Project Structure

```
fastapi-oauth2/
├── app/
│   ├── main.py          # App factory, routers, CORS
│   ├── security.py      # JWT + bcrypt helpers  ← start here
│   ├── models.py        # Pydantic schemas + in-memory DB
│   ├── dependencies.py  # Reusable FastAPI dependencies
│   └── routers/
│       ├── auth.py      # POST /token  POST /register
│       ├── users.py     # GET /users/me  GET /users/
│       └── items.py     # CRUD /items  (owner-only delete)
├── tests/
│   └── test_api.py      # Full integration test suite
└── requirements.txt
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
uvicorn app.main:app --reload

# 3. Open interactive docs
open http://127.0.0.1:8000/docs
```

---

## Try It Out (interactive docs)

1. Go to **http://127.0.0.1:8000/docs**
2. Click the **Authorize** button (top right)
3. Log in with `alice` / `secret123`
4. Try any of the protected endpoints — they'll use your token automatically

---

## Pre-seeded Accounts

| Username | Password    | Status   |
|----------|-------------|----------|
| alice    | secret123   | active   |
| bob      | builder99   | disabled |

---

## Key Security Concepts

### 1. Password Hashing (`security.py`)
Passwords are **never stored in plain text**.  
The standard **bcrypt** library is used to hash on registration and verify on login.

```python
hash_password("secret123")   # → "$2b$12$..."
verify_password("secret123", hashed)  # → True
```

### 2. JWT Tokens (`security.py`)
After login, the server issues a signed **JSON Web Token** containing:
- `sub` — the username
- `exp` — expiry timestamp

The client stores this token and sends it with every request:
```
Authorization: Bearer eyJhbGci...
```

### 3. OAuth2 Password Flow (`routers/auth.py`)
`POST /token` accepts `username` + `password` as **form fields** (not JSON).  
This is the standard OAuth2 password grant required by the spec.

### 4. Protected Dependencies (`dependencies.py`)
`get_current_user` is a reusable **FastAPI dependency** that:
1. Extracts the token from the `Authorization` header
2. Verifies its signature and expiry
3. Looks up the user in the database
4. Raises `HTTP 401` if anything fails

`get_active_user` wraps it and additionally rejects disabled accounts.

### 5. Object-Level Authorization (`routers/items.py`)
Authentication proves *who you are*.  
Authorization proves *what you're allowed to do*.  
The `DELETE /items/{id}` endpoint checks that the caller owns the item:

```python
if item.owner != current_user.username:
    raise HTTPException(status_code=403, detail="Forbidden")
```

---

## Running Tests

```bash
pip install httpx pytest
pytest tests/ -v
```

---

## Production Checklist

- [ ] Load `SECRET_KEY` from an environment variable, not source code
- [ ] Use a real database (PostgreSQL + SQLAlchemy / async)
- [ ] Add HTTPS (TLS termination at nginx / load balancer)
- [ ] Restrict CORS `allow_origins` to your frontend domain
- [ ] Consider refresh tokens for longer sessions
- [ ] Add rate limiting on `/token` to slow brute-force attacks
- [ ] Log authentication failures for monitoring
