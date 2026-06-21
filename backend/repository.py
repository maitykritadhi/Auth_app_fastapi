# backend/repository.py

from sqlalchemy.orm import Session
from backend.models import User


# -------------------------------------------------------------------
# WHY A REPOSITORY?
# -------------------------------------------------------------------
# The repository is the ONLY place in the entire app that writes
# raw database queries (ORM calls).
#
# No other file — not service.py, not main.py — should ever write
# db.query(User).filter(...) directly.
#
# Benefits:
#   - If you switch from SQLite → PostgreSQL, only this file changes
#   - Easy to test in isolation (just pass a fake db session)
#   - Every query has a clear, named method — no magic scattered around
# -------------------------------------------------------------------


class UserRepository:

    def __init__(self, db: Session) -> None:
        # We receive the session from outside (injected), never create it here.
        # This is called Dependency Injection — the repo doesn't care
        # where the session came from, it just uses it.
        self._db = db

    # -------------------------------------------------------------------
    # READS
    # -------------------------------------------------------------------

    def get_by_id(self, user_id: int) -> User | None:
        """
        Fetch a single user by their primary key.
        Returns None if not found — never raises an exception.
        """
        return (
            self._db.query(User)
            .filter(User.id == user_id)
            .first()             # .first() returns None if no match
        )

    def get_by_username(self, username: str) -> User | None:
        """
        Fetch a single user by username.
        Used during login and to check for duplicate usernames.
        Returns None if not found.
        """
        return (
            self._db.query(User)
            .filter(User.username == username)
            .first()
        )

    def get_by_email(self, email: str) -> User | None:
        """
        Fetch a single user by email.
        Used to check for duplicate emails during registration.
        Returns None if not found.
        """
        return (
            self._db.query(User)
            .filter(User.email == email)
            .first()
        )

    # -------------------------------------------------------------------
    # WRITES
    # -------------------------------------------------------------------

    def create(self, username: str, email: str, hashed_password: str) -> User:
        """
        Insert a new user row into the database.

        Steps:
          1. Build the User object (not saved yet)
          2. add()    → stage it (like git add)
          3. commit() → save it to disk (like git commit)
          4. refresh() → reload from DB so we get the auto-generated
                         id and created_at back
        """
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
        )
        self._db.add(user)       # stage
        self._db.commit()        # save to disk
        self._db.refresh(user)   # reload to get id, created_at
        return user