# frontend/api_client.py

from dataclasses import dataclass
from typing import Any
import requests


# -------------------------------------------------------------------
# WHY A SEPARATE API CLIENT?
# -------------------------------------------------------------------
# Without this file, every Streamlit page would need to write
# its own requests.post(...) calls and handle errors manually.
#
# This file centralises that — so login.py and create_account.py
# just call register(...) or login(...) and get back a clean,
# predictable result. No raw requests/HTTP code leaks into the UI.
# -------------------------------------------------------------------

BASE_URL = "http://localhost:8000"
TIMEOUT = 10  # seconds — how long to wait before giving up


# -------------------------------------------------------------------
# RESULT OBJECT
# -------------------------------------------------------------------
# Every function below returns this SAME shape, regardless of
# what happened. This means the UI code never needs to know
# about status codes, JSON parsing, or exceptions — it just
# checks `result.ok` and reads `result.data` or `result.error`.
# -------------------------------------------------------------------

@dataclass
class ApiResult:
    ok: bool                          # True if the call succeeded
    data: dict[str, Any] | None = None    # response JSON on success
    error: str | None = None              # human-readable error message
    status_code: int | None = None        # raw HTTP status (404, 401, etc.)


# -------------------------------------------------------------------
# REGISTER
# -------------------------------------------------------------------

def register(username: str, email: str, password: str) -> ApiResult:
    """
    Calls POST /auth/register on the backend.

    Returns:
        ApiResult(ok=True, data={...}, status_code=201)   on success
        ApiResult(ok=False, error="...", status_code=409) if username/email taken
        ApiResult(ok=False, error="Cannot reach backend") if server is down
    """
    try:
        resp = requests.post(
            f"{BASE_URL}/auth/register",
            json={"username": username, "email": email, "password": password},
            timeout=TIMEOUT,
        )
    except requests.ConnectionError:
        # The backend server isn't running or isn't reachable
        return ApiResult(ok=False, error="Cannot reach the backend. Is it running?")

    if resp.status_code == 201:
        return ApiResult(ok=True, data=resp.json(), status_code=201)

    # Any non-201 response is treated as an error.
    # FastAPI's HTTPException puts the message under "detail".
    return ApiResult(
        ok=False,
        error=resp.json().get("detail", "Registration failed."),
        status_code=resp.status_code,
    )


# -------------------------------------------------------------------
# LOGIN
# -------------------------------------------------------------------

def login(username: str, password: str) -> ApiResult:
    """
    Calls POST /auth/login on the backend.

    Returns:
        ApiResult(ok=True, data={"message": "Congrats..."}, status_code=200)
        ApiResult(ok=False, error="...", status_code=404)  if user not found
        ApiResult(ok=False, error="...", status_code=401)  if wrong password
        ApiResult(ok=False, error="Cannot reach backend")  if server is down
    """
    try:
        resp = requests.post(
            f"{BASE_URL}/auth/login",
            json={"username": username, "password": password},
            timeout=TIMEOUT,
        )
    except requests.ConnectionError:
        return ApiResult(ok=False, error="Cannot reach the backend. Is it running?")

    if resp.status_code == 200:
        return ApiResult(ok=True, data=resp.json(), status_code=200)

    return ApiResult(
        ok=False,
        error=resp.json().get("detail", "Login failed."),
        status_code=resp.status_code,
    )