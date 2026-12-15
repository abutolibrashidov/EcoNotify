from uuid import UUID

from pydantic import BaseModel, Field, model_validator

from app.models.user import UserRole
from app.schemas.auth import UserPublic


class UserCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=1024)
    role: UserRole = UserRole.OPERATOR

    @model_validator(mode="after")
    def normalize_values(self) -> "UserCreate":
        self.full_name = self.full_name.strip()
        self.username = self.username.strip()
        if not self.full_name or not self.username or not self.password.strip():
            raise ValueError("Maydonlar bo'sh bo'lishi mumkin emas.")
        return self


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    username: str | None = Field(default=None, min_length=1, max_length=100)
    role: UserRole | None = None

    @model_validator(mode="after")
    def normalize_values(self) -> "UserUpdate":
        if self.full_name is not None:
            self.full_name = self.full_name.strip()
        if self.username is not None:
            self.username = self.username.strip()
        if self.full_name == "" or self.username == "":
            raise ValueError("Maydonlar bo'sh bo'lishi mumkin emas.")
        return self


class UserStatusUpdate(BaseModel):
    is_active: bool


class PasswordResetRequest(BaseModel):
    password: str = Field(min_length=1, max_length=1024)

    @model_validator(mode="after")
    def password_must_not_be_blank(self) -> "PasswordResetRequest":
        if not self.password.strip():
            raise ValueError("Parol bo'sh bo'lishi mumkin emas.")
        return self


class UserListResponse(BaseModel):
    items: list[UserPublic]
    total: int
