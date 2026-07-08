from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, ConfigDict

from app.models import UserRole


# ---- User ----
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role: UserRole = UserRole.job_seeker


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    role: UserRole
    is_verified: bool

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ---- Job ----
class JobCreate(BaseModel):
    title: str
    description: str
    company: str
    location: Optional[str] = None


class JobOut(BaseModel):
    id: int
    title: str
    description: str
    company: str
    location: Optional[str]
    recruiter_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---- Application ----
class ApplicationOut(BaseModel):
    id: int
    job_id: int
    applicant_id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
