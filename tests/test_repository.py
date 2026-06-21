# tests/test_repository.py

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import SessionLocal, init_db
from backend.repository import UserRepository


# -------------------------------------------------------------------
# SETUP
# -------------------------------------------------------------------
# We use a real SQLite session here (same as the app).
# Each test creates its own repo instance with a fresh session.
# -------------------------------------------------------------------

def get_test_db():
    init_db()
    return SessionLocal()


# -------------------------------------------------------------------
# TESTS
# -------------------------------------------------------------------

def test_create_user():
    db = get_test_db()
    repo = UserRepository(db)

    user = repo.create(
        username="testuser1",
        email="testuser1@example.com",
        hashed_password="fake_hashed_password_1",
    )

    assert user.id is not None         # DB assigned an id
    assert user.username == "testuser1"
    assert user.email == "testuser1@example.com"
    assert user.created_at is not None # DB set this automatically
    print(f"✅ User created: {repr(user)}")

    db.close()


def test_get_by_username_found():
    db = get_test_db()
    repo = UserRepository(db)

    # ensure user exists first
    repo.create(
        username="testuser2",
        email="testuser2@example.com",
        hashed_password="fake_hashed_password_2",
    )

    found = repo.get_by_username("testuser2")
    assert found is not None
    assert found.username == "testuser2"
    print(f"✅ get_by_username found: {repr(found)}")

    db.close()


def test_get_by_username_not_found():
    db = get_test_db()
    repo = UserRepository(db)

    result = repo.get_by_username("ghost_user_xyz")
    assert result is None   # must return None, not raise an error
    print("✅ get_by_username returns None for unknown user")

    db.close()


def test_get_by_email_found():
    db = get_test_db()
    repo = UserRepository(db)

    repo.create(
        username="testuser3",
        email="testuser3@example.com",
        hashed_password="fake_hashed_password_3",
    )

    found = repo.get_by_email("testuser3@example.com")
    assert found is not None
    assert found.email == "testuser3@example.com"
    print(f"✅ get_by_email found: {repr(found)}")

    db.close()


def test_get_by_email_not_found():
    db = get_test_db()
    repo = UserRepository(db)

    result = repo.get_by_email("nobody@nowhere.com")
    assert result is None
    print("✅ get_by_email returns None for unknown email")

    db.close()


def test_get_by_id_found():
    db = get_test_db()
    repo = UserRepository(db)

    created = repo.create(
        username="testuser4",
        email="testuser4@example.com",
        hashed_password="fake_hashed_password_4",
    )

    found = repo.get_by_id(created.id)
    assert found is not None
    assert found.id == created.id
    print(f"✅ get_by_id found: {repr(found)}")

    db.close()


def test_get_by_id_not_found():
    db = get_test_db()
    repo = UserRepository(db)

    result = repo.get_by_id(999999)
    assert result is None
    print("✅ get_by_id returns None for unknown id")

    db.close()


def test_password_is_stored_as_given():
    # Repository stores whatever string you pass as hashed_password.
    # It never hashes — that's the service layer's job (Step 6).
    db = get_test_db()
    repo = UserRepository(db)

    repo.create(
        username="testuser5",
        email="testuser5@example.com",
        hashed_password="i_am_already_hashed",
    )

    found = repo.get_by_username("testuser5")
    assert found.hashed_password == "i_am_already_hashed"
    print("✅ Repository stores hashed_password as-is (no double hashing)")

    db.close()


# -------------------------------------------------------------------
# RUN ALL
# -------------------------------------------------------------------

if __name__ == "__main__":
    test_create_user()
    test_get_by_username_found()
    test_get_by_username_not_found()
    test_get_by_email_found()
    test_get_by_email_not_found()
    test_get_by_id_found()
    test_get_by_id_not_found()
    test_password_is_stored_as_given()
    print("\n✅ All repository.py checks passed!")