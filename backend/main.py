# backend/main.py

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db, init_db
from backend.schemas import (
    UserCreateRequest,
    LoginRequest,
    UserResponse,
    MessageResponse,
)
from backend.service import AuthService


# -------------------------------------------------------------------
# CREATE THE APP
# -------------------------------------------------------------------
app = FastAPI(
    title="Auth App API",
    description="Simple account creation and login service.",
    version="1.0.0",
)


# -------------------------------------------------------------------
# STARTUP EVENT
# -------------------------------------------------------------------
# This runs ONCE when the server starts — before any requests
# are handled. We use it to make sure the `users` table exists.
# -------------------------------------------------------------------

@app.on_event("startup")
def on_startup() -> None:
    init_db()


# -------------------------------------------------------------------
# HEALTH CHECK
# -------------------------------------------------------------------
# A simple route to confirm the server is alive.
# Useful for quick sanity checks: http://localhost:8000/health
# -------------------------------------------------------------------

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}


# -------------------------------------------------------------------
# REGISTER ROUTE
# -------------------------------------------------------------------
# POST /auth/register
#
# Depends(get_db) → FastAPI calls get_db() for us, hands us
#                    a fresh session, and closes it automatically
#                    after the response is sent.
#
# response_model=UserResponse → FastAPI automatically converts
#                    the returned User (ORM object) into the
#                    UserResponse shape (id, username, email only —
#                    hashed_password is stripped out for safety).
# -------------------------------------------------------------------

@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Auth"],
)
def register(payload: UserCreateRequest, db: Session = Depends(get_db)):
    service = AuthService(db)

    try:
        user = service.register_user(payload)
    except ValueError as exc:
        # service raised this when username/email already exists
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    return user


# -------------------------------------------------------------------
# LOGIN ROUTE
# -------------------------------------------------------------------
# POST /auth/login
#
# Two different exceptions from the service become two different
# HTTP status codes — this is what lets the frontend distinguish
# "no account" from "wrong password":
#
#   LookupError → 404 Not Found       → frontend suggests sign-up
#   ValueError  → 401 Unauthorized    → frontend shows password error
# -------------------------------------------------------------------

@app.post(
    "/auth/login",
    response_model=MessageResponse,
    tags=["Auth"],
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    service = AuthService(db)

    try:
        service.authenticate_user(payload.username, payload.password)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        )

    return {"message": "Congrats, you are in!"}