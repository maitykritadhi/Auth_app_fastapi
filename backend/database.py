from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# -------------------------------------------------------------------
# 1. DATABASE URL
# -------------------------------------------------------------------
# SQLite stores everything in a single local file: auth_app.db
# It will be auto-created in your auth_app/ folder on first run.
# The format is always:  sqlite:///./filename.db
DATABASE_URL = "sqlite:///./auth_app.db"

# -------------------------------------------------------------------
# 2. ENGINE
# -------------------------------------------------------------------
# The engine is the actual connection to the database.
# Think of it as the "driver" that knows how to talk to SQLite.
#
# check_same_thread=False is SQLite-specific:
#   By default SQLite only allows one thread to use a connection.
#   FastAPI handles requests across multiple threads, so we
#   turn this restriction off. Safe to do with SQLAlchemy's
#   session management handling it properly.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

# -------------------------------------------------------------------
# 3. SESSION FACTORY
# -------------------------------------------------------------------
# A "session" is like a temporary workspace for DB operations.
# You open one, do your reads/writes, then close it.
#
# SessionLocal is a factory — calling SessionLocal() creates
# a brand new session each time.
#
# autocommit=False → we manually control when to save changes
# autoflush=False  → don't auto-send SQL before every query
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# -------------------------------------------------------------------
# 4. BASE CLASS
# -------------------------------------------------------------------
# All your ORM models (like User) will inherit from this Base.
# SQLAlchemy uses it to keep track of all your tables.
# We define it here so every model imports from one place.
class Base(DeclarativeBase):
    pass


# -------------------------------------------------------------------
# 5. INIT DB
# -------------------------------------------------------------------
# This function creates all tables in the database.
# It reads all models that inherited from Base and builds
# the corresponding tables — only if they don't exist yet.
#
# Called once at app startup (in main.py).
def init_db() -> None:
    from backend.models import User  # import here to avoid circular imports
    Base.metadata.create_all(bind=engine)

# -------------------------------------------------------------------
# 6. GET DB (FastAPI Dependency)
# -------------------------------------------------------------------
# This is a "dependency" — FastAPI calls this automatically
# whenever a route needs a DB session.
#
# The `yield` makes it a generator:
#   - Everything BEFORE yield → setup (open session)
#   - Everything AFTER yield  → teardown (close session)
#
# This guarantees the session is ALWAYS closed, even if an
# error occurs mid-request. No leaked connections.
#
# Usage in a route:
#   def my_route(db: Session = Depends(get_db)):
#       ...
def get_db():
    db = SessionLocal()
    try:
        yield db       # hand the session to the route
    finally:
        db.close()     # always runs, even on exceptions