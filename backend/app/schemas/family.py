"""Pydantic schemas for family care profiles."""

import re
import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

GenderOption = Literal["Male", "Female", "Other"]
BloodGroupOption = Literal["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", "Unknown"]
_SAFE_AVATAR_RE = re.compile(
    r"^(https://[^\s]+|data:image/(jpeg|jpg|png|webp);base64,[A-Za-z0-9+/=]+)$"
)


def _validate_safe_avatar_url(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if not _SAFE_AVATAR_RE.match(cleaned):
        raise ValueError("Avatar must be a PNG, JPEG, or WebP image or an HTTPS URL.")
    return cleaned


def compute_age_years(dob: date | None) -> int | None:
    """Compute completed age in years from date of birth."""
    if dob is None:
        return None
    today = date.today()
    years = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    return max(years, 0)


class CareProfileCreatePayload(BaseModel):
    """Create a new family member care profile."""

    full_name: str = Field(..., min_length=1, max_length=120)
    date_of_birth: date | None = None
    gender: GenderOption
    blood_group: BloodGroupOption | None = None
    relationship_label: str = Field(default="Family Member", min_length=1, max_length=40)
    allergies_summary: str | None = Field(default=None, max_length=1000)
    chronic_conditions: str | None = Field(default=None, max_length=1000)
    avatar_url: str | None = Field(default=None, max_length=350_000)

    @field_validator("date_of_birth")
    @classmethod
    def validate_dob_not_future(cls, value: date | None) -> date | None:
        if value is not None and value > date.today():
            raise ValueError("Birthdate cannot be in the future.")
        return value

    @field_validator("avatar_url")
    @classmethod
    def validate_create_avatar(cls, value: str | None) -> str | None:
        return _validate_safe_avatar_url(value)


class CareProfileUpdatePayload(BaseModel):
    """Update an existing family member care profile."""

    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    date_of_birth: date | None = None
    gender: GenderOption | None = None
    blood_group: BloodGroupOption | None = None
    relationship_label: str | None = Field(default=None, min_length=1, max_length=40)
    allergies_summary: str | None = Field(default=None, max_length=1000)
    chronic_conditions: str | None = Field(default=None, max_length=1000)
    avatar_url: str | None = Field(default=None, max_length=350_000)

    @field_validator("date_of_birth")
    @classmethod
    def validate_dob_not_future(cls, value: date | None) -> date | None:
        if value is not None and value > date.today():
            raise ValueError("Birthdate cannot be in the future.")
        return value

    @field_validator("avatar_url")
    @classmethod
    def validate_update_avatar(cls, value: str | None) -> str | None:
        return _validate_safe_avatar_url(value)


class CareProfileDetail(BaseModel):
    """Full care profile details returned to the frontend."""

    id: uuid.UUID
    family_id: uuid.UUID
    linked_user_id: uuid.UUID | None = None
    full_name: str
    date_of_birth: date | None = None
    age_years: int | None = None
    gender: str | None = None
    blood_group: str | None = None
    relationship_label: str
    avatar_url: str | None = None
    allergies_summary: str | None = None
    chronic_conditions: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
