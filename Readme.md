# Auth App — FastAPI + Streamlit + SQLite

A minimal, well-structured two-page authentication app built with clean
LLD (Low-Level Design) principles: clear separation between routes,
business logic, data access, and UI.

---

## Project Structure

```
auth_app/
├── backend/
│   ├── __init__.py
│   ├── database.py      # SQLAlchemy engine, session, init_db()
│   ├── models.py         # ORM table definitions (User)
│   ├── schemas.py        # Pydantic request/response models
│   ├── repository.py     # Data Access Layer (raw DB reads/writes)
│   ├── service.py         # Business Logic Layer (hashing, rules)
│   └── main.py             # FastAPI routes
├── frontend/
│   ├── __init__.py
│   ├── api_client.py       # HTTP wrapper for the FastAPI backend
│   ├── app.py               # Streamlit entry point + page routing
│   └── pages/
│       ├── __init__.py
│       ├── login.py            # Login page
│       └── create_account.py   # Registration page
├── tests/
│   ├── __init__.py
│   ├── test_db.py
│   ├── test_schemas.py
│   ├── test_repository.py
│   ├── test_service.py
│   └── test_api_client.py
├── requirements.txt
└── README.md
```

---

## LLD Principles Applied

| Principle | How it shows up here |
|---|---|
| **Single Responsibility** | Each file owns exactly one concern (routing, DB, business rules, HTTP client, UI page) |
| **Layered Architecture** | Route → Service → Repository → DB — nothing skips a layer |
| **Dependency Injection** | FastAPI's `Depends(get_db)` injects the session; service/repo just receive it |
| **Schema Validation** | Pydantic schemas enforce the API contract at the boundary |
| **Password Security** | `passlib[bcrypt]` hashes passwords; plain text is never stored |
| **Error Semantics** | `LookupError` (no account) vs `ValueError` (wrong password) map to distinct HTTP codes (404 vs 401) |

---

## Setup & Run

### 1. Install dependencies
```bash
cd auth_app
pip install -r requirements.txt
```

### 2. Start the FastAPI backend (Terminal 1)
```bash
uvicorn backend.main:app --reload --port 8000
```

### 3. Start the Streamlit frontend (Terminal 2)
```bash
streamlit run frontend/app.py
```

### 4. Open in browser
- **Streamlit UI** → http://localhost:8501
- **API docs (Swagger)** → http://localhost:8000/docs

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/health` | Liveness probe |
| `POST` | `/auth/register` | Create a new account |
| `POST` | `/auth/login` | Log in |

### Register payload
```json
{ "username": "alice", "email": "alice@example.com", "password": "secret123" }
```

### Login payload
```json
{ "username": "alice", "password": "secret123" }
```

---

## Behaviour

- **User not found on login** → `404` → "Go to Create Account" button shown
- **Wrong password** → `401` → password error only (no signup nudge)
- **Successful login** → `200` → "Congrats, you are in!" 🎉 + balloons
- **Duplicate username/email on register** → `409` → inline conflict message

---

## Running Tests

Each layer has its own test file so you can verify it in isolation as you build:

```bash
# Backend layers (no server needs to be running)
python tests/test_db.py
python tests/test_schemas.py
python tests/test_repository.py
python tests/test_service.py

# API client (requires the FastAPI server running in another terminal)
uvicorn backend.main:app --reload --port 8000   # Terminal 1
python tests/test_api_client.py                  # Terminal 2
```

---

## How It Was Built — Bottom-Up Order

This app was built foundation-first so every new file had something
real to import and test against:

```
1. requirements.txt   → install all dependencies upfront
2. database.py         → DB engine, session factory, init_db()
3. models.py            → User table shape
4. schemas.py            → API request/response contracts
5. repository.py          → isolated DB queries
6. service.py               → business rules + password hashing
7. main.py                    → FastAPI routes (backend complete & testable here)
8. api_client.py                → frontend's HTTP bridge to the backend
9. create_account.py              → registration page
10. login.py                        → login page
11. app.py                            → sidebar navigation, ties pages together
```

### Why this order works

```
database.py   →  gives SessionLocal (the DB session)
       ↓
models.py     →  defines User (the table shape)
       ↓
repository.py →  uses Session + User to read/write DB
       ↓
service.py    →  uses repository + schemas to enforce business rules
       ↓
main.py       →  exposes service over HTTP, using schemas for validation
       ↓
api_client.py →  frontend's bridge, calls main.py over HTTP
       ↓
pages/        →  call api_client, render results
       ↓
app.py        →  routes between pages, launches the whole app
```

Each layer only depends on the layer directly below it — that's the
core separation-of-concerns idea this project follows throughout.

---

## Tech Stack

- **FastAPI** — backend API framework
- **SQLAlchemy** — ORM for SQLite
- **SQLite** — lightweight file-based database (`auth_app.db`)
- **Pydantic** — request/response validation
- **Passlib (bcrypt)** — secure password hashing
- **Streamlit** — frontend UI
- **Requests** — HTTP client used by the frontend


## CLAUDE LINK : https://claude.ai/share/8eee8974-bb01-42b4-992d-9ceef84e9af9 