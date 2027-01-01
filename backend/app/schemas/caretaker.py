"""Pydantic schemas for Caretaker & Nurse registration, search, and connection requests."""

import re
import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from app.schemas.family import _validate_safe_avatar_url
from app.utils.validators import normalize_identifier

CaretakerRole = Literal["nurse", "caretaker"]
IdProofType = Literal["Aadhaar Card", "PAN Card", "Passport", "Voter ID", "Driving License"]
ShiftOption = Literal["Full Day (24h)", "Day Shift", "Night Shift", "Hourly Visit"]
ConnectionStatus = Literal["pending", "accepted", "declined"]

_SAFE_DOC_RE = re.compile(
    r"^(https://[^\s]+|data:image/(jpeg|jpg|png|webp);base64,[A-Za-z0-9+/=]+)$"
)


def mask_government_id(raw_id: str) -> str:
    """Mask government ID number so only the last 4 characters are stored."""
    cleaned = re.sub(r"[\s\-]+", "", raw_id.strip().upper())
    if len(cleaned) < 4:
        raise ValueError("Government ID number must have at least 4 characters.")
    if len(cleaned) <= 4:
        return f"XXXX-{cleaned}"
    return f"XXXX-XXXX-{cleaned[-4:]}"


def _clean_string_list(items: list[str]) -> list[str]:
    result: list[str] = []
    for item in items:
        val = item.strip()
        if val and val not in result:
            result.append(val)
    return result


class CaretakerRegisterPayload(BaseModel):
    """Register or update the user's Nurse/Caretaker profile with mandatory ID check."""

    role: CaretakerRole
    full_name: str = Field(..., min_length=2, max_length=120)
    phone: str = Field(..., min_length=7, max_length=32)
    workplace_name: str = Field(..., min_length=2, max_length=160)
    city: str = Field(..., min_length=2, max_length=80)
    area: str | None = Field(default=None, max_length=120)
    experience_years: int = Field(default=0, ge=0, le=60)
    specialties: list[str] = Field(..., min_length=1, max_length=10)
    languages: list[str] = Field(default_factory=lambda: ["English", "Hindi"], min_length=1)
    shift_availability: ShiftOption = "Day Shift"
    daily_rate_inr: int | None = Field(default=None, ge=100, le=50000)
    bio: str | None = Field(default=None, max_length=1000)
    avatar_url: str | None = Field(default=None, max_length=350_000)

    # Mandatory Identity Check fields
    id_type: IdProofType
    id_number: str = Field(..., min_length=4, max_length=32)
    id_document_url: str = Field(..., min_length=10, max_length=500_000)
    license_number: str | None = Field(default=None, max_length=64)
    is_available: bool = True

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        return normalize_identifier("sms", value)

    @field_validator("specialties", "languages")
    @classmethod
    def validate_lists(cls, value: list[str]) -> list[str]:
        cleaned = _clean_string_list(value)
        if not cleaned:
            raise ValueError("Please provide at least one item.")
        return cleaned

    @field_validator("avatar_url")
    @classmethod
    def validate_avatar(cls, value: str | None) -> str | None:
        return _validate_safe_avatar_url(value)

    @field_validator("id_document_url")
    @classmethod
    def validate_id_doc(cls, value: str) -> str:
        cleaned = value.strip()
        if not _SAFE_DOC_RE.match(cleaned):
            raise ValueError(
                "Identity proof document must be a PNG, JPEG, or WebP image (or HTTPS link)."
            )
        return cleaned

    @field_validator("id_number")
    @classmethod
    def validate_id_number(cls, value: str) -> str:
        cleaned = re.sub(r"[\s\-]+", "", value.strip())
        if len(cleaned) < 4:
            raise ValueError("Government ID number must be at least 4 characters.")
        return value.strip()

    @model_validator(mode="after")
    def validate_nurse_license(self) -> "CaretakerRegisterPayload":
        if self.role == "nurse" and not (self.license_number and self.license_number.strip()):
            raise ValueError(
                "Registered nurses must enter their Nursing Council / License registration number."
            )
        return self


class CaretakerUpdatePayload(BaseModel):
    """Partial update for an existing registered Nurse/Caretaker profile."""

    role: CaretakerRole | None = None
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, min_length=7, max_length=32)
    workplace_name: str | None = Field(default=None, min_length=2, max_length=160)
    city: str | None = Field(default=None, min_length=2, max_length=80)
    area: str | None = Field(default=None, max_length=120)
    experience_years: int | None = Field(default=None, ge=0, le=60)
    specialties: list[str] | None = Field(default=None, min_length=1, max_length=10)
    languages: list[str] | None = Field(default=None, min_length=1, max_length=10)
    shift_availability: ShiftOption | None = None
    daily_rate_inr: int | None = Field(default=None, ge=100, le=50000)
    bio: str | None = Field(default=None, max_length=1000)
    avatar_url: str | None = Field(default=None, max_length=350_000)
    id_type: IdProofType | None = None
    id_number: str | None = Field(default=None, min_length=4, max_length=32)
    id_document_url: str | None = Field(default=None, min_length=10, max_length=500_000)
    license_number: str | None = Field(default=None, max_length=64)
    is_available: bool | None = None

    @field_validator("phone")
    @classmethod
    def validate_opt_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_identifier("sms", value)

    @field_validator("avatar_url")
    @classmethod
    def validate_opt_avatar(cls, value: str | None) -> str | None:
        return _validate_safe_avatar_url(value)

    @field_validator("id_document_url")
    @classmethod
    def validate_opt_doc(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not _SAFE_DOC_RE.match(cleaned):
            raise ValueError(
                "Identity proof document must be a PNG, JPEG, or WebP image (or HTTPS link)."
            )
        return cleaned


class CaretakerPublicCard(BaseModel):
    """Public search card (never exposes raw government ID or document image)."""

    id: str
    source: Literal["registered", "directory"]
    role: CaretakerRole
    full_name: str
    workplace_name: str
    city: str
    area: str | None = None
    experience_years: int
    specialties: list[str]
    languages: list[str]
    shift_availability: str
    daily_rate_inr: int | None = None
    bio: str | None = None
    avatar_url: str | None = None
    id_type: str
    verification_status: str
    is_verified: bool
    is_available: bool
    rating: float
    phone_masked: str
    is_own_profile: bool = False


class CareConnectionRequestDetail(BaseModel):
    """Connection request item for either the requesting family or receiving caretaker."""

    id: uuid.UUID
    patient_name: str
    target_caretaker_id: str
    caretaker_name: str
    caretaker_role: str
    caretaker_workplace: str
    preferred_shift: str
    start_date: date | None = None
    notes: str | None = None
    status: ConnectionStatus
    contact_phone: str | None = None
    responded_at: datetime | None = None
    created_at: datetime


class CaretakerDashboardDetail(BaseModel):
    """Owner-only dashboard view showing workplace, identity check, and incoming requests."""

    id: uuid.UUID
    role: CaretakerRole
    full_name: str
    phone: str
    workplace_name: str
    city: str
    area: str | None = None
    experience_years: int
    specialties: list[str]
    languages: list[str]
    shift_availability: str
    daily_rate_inr: int | None = None
    bio: str | None = None
    avatar_url: str | None = None
    id_type: str
    id_number_masked: str
    id_document_url: str
    license_number: str | None = None
    verification_status: str
    is_available: bool
    rating: float
    incoming_requests: list[CareConnectionRequestDetail] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class CaretakerOverviewResponse(BaseModel):
    """Combined payload for Search tab + My Caretaker/Nurse Dashboard + Sent Requests."""

    my_profile: CaretakerDashboardDetail | None = None
    directory: list[CaretakerPublicCard]
    available_cities: list[str]
    available_specialties: list[str]
    sent_requests: list[CareConnectionRequestDetail]


class CareConnectionRequestCreatePayload(BaseModel):
    """Request care from a Nurse or Caretaker."""

    target_caretaker_id: str = Field(..., min_length=2, max_length=64)
    care_profile_id: uuid.UUID | None = None
    patient_name: str | None = Field(default=None, max_length=120)
    preferred_shift: ShiftOption = "Day Shift"
    start_date: date | None = None
    notes: str | None = Field(default=None, max_length=1000)


class CareConnectionRequestRespondPayload(BaseModel):
    """Accept or decline an incoming family care request."""

    status: Literal["accepted", "declined"]
