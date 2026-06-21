# tests/test_schemas.py

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from pydantic import ValidationError
from backend.schemas import UserCreateRequest, LoginRequest, UserResponse


# -------------------------------------------------------------------
# UserCreateRequest tests
# -------------------------------------------------------------------

def test_valid_registration():
    user = UserCreateRequest(
        username="alice123",
        email="alice@example.com",
        password="secret123"
    )
    assert user.username == "alice123"
    assert user.email == "alice@example.com"
    print("✅ Valid registration schema works")


def test_username_too_short():
    with pytest.raises(ValidationError) as exc:
        UserCreateRequest(username="ab", email="a@b.com", password="secret123")
    assert "at least 3" in str(exc.value)
    print("✅ Short username correctly rejected")


def test_username_too_long():
    with pytest.raises(ValidationError):
        UserCreateRequest(username="a" * 51, email="a@b.com", password="secret123")
    print("✅ Long username correctly rejected")


def test_username_special_characters():
    with pytest.raises(ValidationError) as exc:
        UserCreateRequest(username="ali ce!", email="a@b.com", password="secret123")
    assert "letters and numbers" in str(exc.value)
    print("✅ Special characters in username correctly rejected")


def test_invalid_email():
    with pytest.raises(ValidationError):
        UserCreateRequest(username="alice", email="not-an-email", password="secret123")
    print("✅ Invalid email correctly rejected")


def test_password_too_short():
    with pytest.raises(ValidationError) as exc:
        UserCreateRequest(username="alice", email="a@b.com", password="abc")
    assert "at least 6" in str(exc.value)
    print("✅ Short password correctly rejected")


def test_username_stripped():
    # Leading/trailing spaces should be removed automatically
    user = UserCreateRequest(username="  alice123  ", email="a@b.com", password="secret123")
    assert user.username == "alice123"
    print("✅ Username whitespace stripped correctly")


# -------------------------------------------------------------------
# LoginRequest tests
# -------------------------------------------------------------------

def test_valid_login():
    req = LoginRequest(username="alice", password="secret123")
    assert req.username == "alice"
    print("✅ Valid login schema works")


def test_login_missing_password():
    with pytest.raises(ValidationError):
        LoginRequest(username="alice")
    print("✅ Login with missing password correctly rejected")


# -------------------------------------------------------------------
# UserResponse tests
# -------------------------------------------------------------------

def test_user_response():
    # Simulate what comes back from the DB (as a dict here for simplicity)
    resp = UserResponse(id=1, username="alice", email="alice@example.com")
    assert resp.id == 1
    assert not hasattr(resp, "hashed_password")  # must never be present
    print("✅ UserResponse has no hashed_password field")


# -------------------------------------------------------------------
# Run all
# -------------------------------------------------------------------

if __name__ == "__main__":
    test_valid_registration()
    test_username_too_short()
    test_username_too_long()
    test_username_special_characters()
    test_invalid_email()
    test_password_too_short()
    test_username_stripped()
    test_valid_login()
    test_login_missing_password()
    test_user_response()
    print("\n✅ All schemas.py checks passed!")