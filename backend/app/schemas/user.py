"""User and care profile schemas."""

import uuid
from datetime import date

from pydantic import BaseModel, Field

from app.schemas.auth import UserSummary


class CareProfileSummary(BaseModel):
    """Summary of a care profile accessible to the user."""

    id: uuid.UUID
    family_id: uuid.UUID
    full_name: str
    relationship_label: str
    gender: str | None = None
    blood_group: str | None = None
    date_of_birth: date | None = None
    avatar_url: str | None = None

    model_config = {"from_attributes": True}


class CaretakerBadgeSummary(BaseModel):
    """Compact summary shown on the user's dashboard when registered as Nurse/Caretaker."""

    id: uuid.UUID
    role: str
    workplace_name: str
    city: str
    verification_status: str
    is_available: bool

    model_config = {"from_attributes": True}


class UserMeResponse(BaseModel):
    """Current authenticated user along with accessible care profiles."""

    user: UserSummary
    profiles: list[CareProfileSummary]
    caretaker_profile: CaretakerBadgeSummary | None = None


class UpdateMePayload(BaseModel):
    """Payload to update the current user's basic details."""

    full_name: str = Field(..., min_length=1, max_length=120)
