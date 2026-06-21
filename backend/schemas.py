from pydantic import BaseModel, EmailStr, field_validator

# -------------------------------------------------------------------
# WHY SCHEMAS ARE SEPARATE FROM MODELS
# -------------------------------------------------------------------
# models.py  = shape of data IN the database (SQLAlchemy)
# schemas.py = shape of data IN/OUT the API (Pydantic)
#
# They look similar but serve different purposes:
#
#  models.py → talks to SQLite
#  schemas.py → talks to the outside world (forms, responses)
#
# Key safety rule: UserResponse never includes hashed_password.
# Even though the DB has it, we never send it back to the client.
# -------------------------------------------------------------------

class UserCreateRequest(BaseModel):
    username: str
    email: EmailStr   # Pydantic validates email format for free
    password: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        v = v.strip()                    # remove accidental spaces
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters.")
        if len(v) > 50:
            raise ValueError("Username cannot exceed 50 characters.")
        if not v.isalnum():
            raise ValueError("Username can only contain letters and numbers.")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters.")
        return v
    

# -------------------------------------------------------------------
# 2. LOGIN REQUEST
# -------------------------------------------------------------------
# What the frontend sends when someone fills the Login form.
# Simple — just username and password, no extra validation needed.
# -------------------------------------------------------------------

class LoginRequest(BaseModel):
    username: str
    password: str


# -------------------------------------------------------------------
# 3. USER RESPONSE
# -------------------------------------------------------------------
# What we send BACK to the client after successful registration.
# Notice: no password field here — intentional!
#
# model_config from_attributes=True lets Pydantic read directly
# from a SQLAlchemy User object (which has attributes, not dict keys).
# -------------------------------------------------------------------

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    model_config = {"from_attributes": True}


# -------------------------------------------------------------------
# 4. MESSAGE RESPONSE
# -------------------------------------------------------------------
# Generic wrapper for simple success messages.
# e.g. {"message": "Congrats, you are in!"}
# -------------------------------------------------------------------

class MessageResponse(BaseModel):
    message: str


# -------------------------------------------------------------------
# 5. ERROR RESPONSE
# -------------------------------------------------------------------
# Generic wrapper for error messages.
# e.g. {"detail": "Username already taken."}
# FastAPI uses `detail` by convention for HTTP errors.
# -------------------------------------------------------------------

class ErrorResponse(BaseModel):
    detail: str