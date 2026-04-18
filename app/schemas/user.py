from pydantic import BaseModel, EmailStr, ConfigDict, Field
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "Admin"
    MANAGER = "Manager"
    MEMBER = "Member"


# 🔹 Base schema (reusable)
class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: UserRole


# 🔹 Create user
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=72)


# 🔹 Response schema
class UserResponse(UserBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# 🔹 Login schema
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
