"""Authentication and OTP schemas."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class OtpRequestPayload(BaseModel):
    """Request an OTP code via email (default) or SMS."""

    channel: Literal["email", "sms"] = "email"
    identifier: str = Field(..., min_length=3, max_length=320)
    purpose: Literal["login"] = "login"


class OtpRequestResponse(BaseModel):
    """Confirmation returned after dispatching an OTP."""

    channel: Literal["email", "sms"]
    masked_identifier: str
    expires_in_seconds: int
    resend_cooldown_seconds: int


class OtpVerifyPayload(BaseModel):
    """Verify an OTP code to establish an authenticated session."""

    channel: Literal["email", "sms"] = "email"
    identifier: str = Field(..., min_length=3, max_length=320)
    otp: str = Field(..., pattern=r"^\d{6}$")
    full_name: str | None = Field(default=None, min_length=1, max_length=120)


class UserSummary(BaseModel):
    """Authenticated user profile summary."""

    id: uuid.UUID
    email: str | None = None
    phone: str | None = None
    full_name: str | None = None
    is_active: bool
    last_login_at: datetime | None = None

    model_config = {"from_attributes": True}


class AuthTokenResponse(BaseModel):
    """Session payload returned after successful OTP verification or refresh."""

    access_token: str
    token_type: str = "bearer"
    expires_in_seconds: int
    user: UserSummary
    is_new_user: bool = False
