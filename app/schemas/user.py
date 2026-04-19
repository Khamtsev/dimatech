from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

_MIN_PASSWORD_LEN = 8


class UserBase(BaseModel):
    email: EmailStr
    full_name: str


class UserCreate(UserBase):
    password: str = Field(min_length=_MIN_PASSWORD_LEN)


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = Field(
        default=None,
        min_length=_MIN_PASSWORD_LEN,
    )


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_admin: bool


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
