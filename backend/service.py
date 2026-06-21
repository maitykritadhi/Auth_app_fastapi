# backend/service.py

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from backend.models import User
from backend.repository import UserRepository
from backend.schemas import UserCreateRequest


# -------------------------------------------------------------------
# WHY A SERVICE LAYER?
# -------------------------------------------------------------------
# The repository only knows how to read/write rows.
# It has NO opinion about business rules like:
#   - "usernames must be unique"
#   - "passwords must be hashed before storing"
#   - "wrong password vs no account are different errors"
#
# The service layer is where all of THAT logic lives.
#
#   Route (main.py)  → "should I let this happen?"
#   Service          → decides YES/NO and WHY
#   Repository       → just executes DB reads/writes
# -------------------------------------------------------------------


# -------------------------------------------------------------------
# PASSWORD HASHING SETUP
# -------------------------------------------------------------------
# CryptContext handles all the bcrypt details for us.
# We NEVER store plain-text passwords — only this irreversible hash.
# -------------------------------------------------------------------

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _hash_password(plain: str) -> str:
    """Turn a plain password into a secure bcrypt hash."""
    return _pwd_context.hash(plain)


def _verify_password(plain: str, hashed: str) -> bool:
    """Check if a plain password matches a stored hash."""
    return _pwd_context.verify(plain, hashed)


# -------------------------------------------------------------------
# AUTH SERVICE
# -------------------------------------------------------------------

class AuthService:

    def __init__(self, db: Session) -> None:
        # The service builds its own repository using the session
        # it was given. It never talks to the DB directly.
        self._repo = UserRepository(db)

    # -------------------------------------------------------------------
    # REGISTRATION
    # -------------------------------------------------------------------

    def register_user(self, payload: UserCreateRequest) -> User:
        """
        Business rules for creating a new account:
          1. Username must not already exist
          2. Email must not already exist
          3. Password must be hashed before saving

        Raises:
            ValueError: if username or email is taken
        """
        if self._repo.get_by_username(payload.username):
            raise ValueError(f"Username '{payload.username}' is already taken.")

        if self._repo.get_by_email(payload.email):
            raise ValueError(f"Email '{payload.email}' is already registered.")

        hashed = _hash_password(payload.password)

        return self._repo.create(
            username=payload.username,
            email=payload.email,
            hashed_password=hashed,
        )

    # -------------------------------------------------------------------
    # LOGIN
    # -------------------------------------------------------------------

    def authenticate_user(self, username: str, password: str) -> User:
        """
        Business rules for logging in:
          1. User must exist
          2. Password must match the stored hash

        We use TWO different exception types so the route (and
        eventually the UI) can tell these apart:

            LookupError → "no account found"   → suggest sign-up
            ValueError  → "wrong password"     → just show an error

        Raises:
            LookupError: if no user has this username
            ValueError: if the password is incorrect
        """
        user = self._repo.get_by_username(username)

        if user is None:
            raise LookupError(f"No account found for username '{username}'.")

        if not _verify_password(password, user.hashed_password):
            raise ValueError("Incorrect password.")

        return user