from sqlalchemy import Column, Integer, String, DateTime, func
from backend.database import Base

# -------------------------------------------------------------------
# USER MODEL
# -------------------------------------------------------------------
# This class represents the `users` table in the database.
# Each attribute with Column() becomes a column in that table.
#
# By inheriting from Base, SQLAlchemy knows to include this
# table when init_db() calls Base.metadata.create_all()
# -------------------------------------------------------------------

class User(Base):
    __tablename__ = "users" # exact table name in the SQLite file

    # ---------------------------
    # COLUMNS
    # ---------------------------

    id = Column(Integer, primary_key=True, index=True)  # auto-incrementing ID
    username = Column(String, unique=True, index=True, nullable=False) # unique username
    email = Column(String, unique=True, index=True, nullable=False)    # unique email
    hashed_password = Column(String, nullable=False) # hashed password
    created_at = Column(DateTime(timezone=True), server_default=func.now()) # timestamp of when the user was created

    # ---------------------------
    # REPR
    # ---------------------------
    # Just for debugging — lets you print a User object nicely.
    # e.g.  <User id=1 username='alice'>
    def __repr__(self):
        return f"<User id={self.id} username='{self.username}'>"
    
    