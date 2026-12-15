import re
from decimal import Decimal, ROUND_HALF_UP
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def normalize_phone_number(value: str | None) -> str | None:
    if value is None:
        return None
    compact = re.sub(r"[\s\-()]+", "", value)
    if not compact:
        return None
    match = re.fullmatch(r"(?:\+?998)?(\d{9})", compact)
    if match is None:
        raise ValueError("Telefon raqami O'zbekiston formatida bo'lishi kerak.")
    return f"+998{match.group(1)}"


class CitizenBase(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)
    external_id: str | None = Field(default=None, max_length=255)
    phone_number: str | None = Field(default=None, max_length=50)
    address: str | None = Field(default=None, max_length=500)
    region_id: UUID | None = None
    debt_amount: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=14, decimal_places=2)

    @field_validator("full_name")
    @classmethod
    def normalize_full_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("To'liq ism bo'sh bo'lishi mumkin emas.")
        return value

    @field_validator("external_id", "address", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("phone_number")
    @classmethod
    def normalize_phone(cls, value: str | None) -> str | None:
        return normalize_phone_number(value)

    @field_validator("debt_amount")
    @classmethod
    def normalize_debt(cls, value: Decimal) -> Decimal:
        return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class CitizenCreate(CitizenBase):
    pass


class CitizenUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    external_id: str | None = Field(default=None, max_length=255)
    phone_number: str | None = Field(default=None, max_length=50)
    address: str | None = Field(default=None, max_length=500)
    region_id: UUID | None = None
    debt_amount: Decimal | None = Field(default=None, ge=0, max_digits=14, decimal_places=2)

    @field_validator("full_name")
    @classmethod
    def normalize_full_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("To'liq ism bo'sh bo'lishi mumkin emas.")
        return value

    @field_validator("external_id", "address", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("phone_number")
    @classmethod
    def normalize_phone(cls, value: str | None) -> str | None:
        return normalize_phone_number(value)

    @field_validator("debt_amount")
    @classmethod
    def normalize_debt(cls, value: Decimal | None) -> Decimal | None:
        if value is None:
            return None
        return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class CitizenStatusUpdate(BaseModel):
    is_active: bool


class CitizenPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    external_id: str | None
    full_name: str
    phone_number: str | None
    address: str | None
    region_id: UUID | None
    debt_amount: Decimal
    is_active: bool


class CitizenListResponse(BaseModel):
    items: list[CitizenPublic]
    total: int
    page: int
    page_size: int


class CitizenQuery(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    search: str | None = Field(default=None, max_length=255)
    region_id: UUID | None = None
    district_id: UUID | None = None
    is_active: bool | None = None
    sort_by: Literal["name", "debt_amount", "created_at"] = "created_at"
    sort_order: Literal["asc", "desc"] = "desc"

    @field_validator("search")
    @classmethod
    def normalize_search(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None
