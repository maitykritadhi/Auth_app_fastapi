# tests/test_db.py

import sys
import os

# Add the auth_app/ root to Python's path so it can find the `backend` package
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import engine, SessionLocal, init_db

def test_db_initialises():
    init_db()
    print("✅ DB initialised — auth_app.db created")

def test_session_opens_and_closes():
    db = SessionLocal()
    print("✅ Session opened")
    db.close()
    print("✅ Session closed")

def test_user_table_exists():
    # Check the `users` table was actually created in the DB
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    assert "users" in tables, "❌ users table not found!"
    print("✅ `users` table exists in DB")


def test_user_columns():
    # Check all expected columns are present
    from sqlalchemy import inspect
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("users")]
    expected = ["id", "username", "email", "hashed_password", "created_at"]
    for col in expected:
        assert col in columns, f"❌ Missing column: {col}"
    print(f"✅ All columns present: {columns}")

if __name__ == "__main__":
    test_db_initialises()
    test_session_opens_and_closes()
    test_user_table_exists()
    test_user_columns()
    print("\n✅ All database.py checks passed!")