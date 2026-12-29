"""Authentication and OTP lifecycle service."""

import logging
from datetime import timedelta
from typing import Literal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import AppException
from app.core.security import (
    create_access_token,
    generate_otp_code,
    generate_refresh_token,
    hash_otp,
    hash_password,
    hash_token,
    verify_otp_hash,
    verify_password,
)
from app.integrations.email_verifier import verify_email_exists
from app.integrations.notification_provider import OtpNotificationProvider
from app.models.user import User
from app.repositories.auth_repository import AuthRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    AuthTokenResponse,
    CheckEmailResponse,
    ForgotPasswordResponse,
    OtpRequestResponse,
    UserSummary,
)
from app.utils.time import ensure_utc, utcnow
from app.utils.validators import mask_identifier, normalize_identifier

logger = logging.getLogger(__name__)


class AuthService:
    """Coordinates OTP generation/verification and JWT/refresh token lifecycle."""

    def __init__(self, db: AsyncSession, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.auth_repo = AuthRepository(db)
        self.user_repo = UserRepository(db)
        self.notifier = OtpNotificationProvider(settings)

    async def request_otp(
        self,
        channel: Literal["email", "sms"],
        raw_identifier: str,
        purpose: str = "login",
    ) -> OtpRequestResponse:
        identifier = normalize_identifier(channel, raw_identifier)
        now = utcnow()

        latest = await self.auth_repo.get_latest_otp(identifier, purpose=purpose)
        if latest and latest.consumed_at is None:
            elapsed = (now - ensure_utc(latest.created_at)).total_seconds()
            if elapsed < self.settings.OTP_RESEND_COOLDOWN_SECONDS:
                retry_after = int(self.settings.OTP_RESEND_COOLDOWN_SECONDS - elapsed)
                raise AppException(
                    code="OTP_COOLDOWN",
                    message=f"Please wait {retry_after} seconds before requesting another code.",
                    status_code=429,
                    details={"retry_after_seconds": retry_after},
                )

        await self.auth_repo.invalidate_active_otps(identifier, purpose=purpose)

        otp_code = generate_otp_code(6)
        otp_digest = hash_otp(identifier, otp_code, self.settings.SECRET_KEY)
        expires_at = now + timedelta(minutes=self.settings.OTP_EXPIRE_MINUTES)

        await self.auth_repo.create_otp(
            identifier=identifier,
            channel=channel,
            otp_hash=otp_digest,
            expires_at=expires_at,
            purpose=purpose,
        )
        try:
            await self.notifier.send_otp(channel, identifier, otp_code)
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

        return OtpRequestResponse(
            channel=channel,
            masked_identifier=mask_identifier(channel, identifier),
            expires_in_seconds=self.settings.OTP_EXPIRE_MINUTES * 60,
            resend_cooldown_seconds=self.settings.OTP_RESEND_COOLDOWN_SECONDS,
        )

    async def verify_otp(
        self,
        channel: Literal["email", "sms"],
        raw_identifier: str,
        otp_code: str,
        full_name: str | None = None,
        user_agent: str | None = None,
    ) -> tuple[AuthTokenResponse, str]:
        identifier = normalize_identifier(channel, raw_identifier)
        now = utcnow()

        record = await self.auth_repo.get_latest_otp(identifier, purpose="login")
        if record is None or record.channel != channel or record.consumed_at is not None:
            raise AppException(
                code="OTP_INVALID",
                message="Invalid or already used verification code.",
                status_code=400,
            )

        if ensure_utc(record.expires_at) < now:
            record.consumed_at = now
            await self.db.commit()
            raise AppException(
                code="OTP_EXPIRED",
                message="Your verification code has expired. Please request a new one.",
                status_code=400,
            )

        if record.attempts >= self.settings.OTP_MAX_ATTEMPTS:
            record.consumed_at = now
            await self.db.commit()
            raise AppException(
                code="OTP_MAX_ATTEMPTS",
                message="Too many incorrect attempts. Please request a new verification code.",
                status_code=429,
            )

        if not verify_otp_hash(identifier, otp_code, record.otp_hash, self.settings.SECRET_KEY):
            record.attempts += 1
            if record.attempts >= self.settings.OTP_MAX_ATTEMPTS:
                record.consumed_at = now
            await self.db.commit()
            remaining = max(self.settings.OTP_MAX_ATTEMPTS - record.attempts, 0)
            raise AppException(
                code="OTP_INCORRECT",
                message="Incorrect verification code.",
                status_code=400,
                details={"remaining_attempts": remaining},
            )

        record.consumed_at = now

        user = await self.user_repo.get_by_identifier(channel, identifier)
        is_new_user = False
        if user is None:
            is_new_user = True
            user = await self.user_repo.create_user_with_default_profile(
                channel=channel,
                identifier=identifier,
                full_name=full_name,
            )
        else:
            if not user.is_active:
                raise AppException(
                    code="USER_DISABLED",
                    message="This account has been deactivated.",
                    status_code=403,
                )
            user.last_login_at = now
            if full_name and not user.full_name:
                user.full_name = full_name

        return await self._issue_session(user, is_new_user=is_new_user, user_agent=user_agent)

    async def refresh_session(
        self,
        raw_refresh_token: str | None,
        user_agent: str | None = None,
    ) -> tuple[AuthTokenResponse, str]:
        if not raw_refresh_token:
            raise AppException(
                code="REFRESH_MISSING",
                message="Authentication session not found.",
                status_code=401,
            )

        token_digest = hash_token(raw_refresh_token)
        session = await self.auth_repo.get_refresh_session_by_hash(token_digest)
        now = utcnow()

        if session is None:
            raise AppException(
                code="REFRESH_INVALID",
                message="Invalid authentication session.",
                status_code=401,
            )

        if session.revoked_at is not None:
            # Reuse detection: revoke all active sessions for this user.
            logger.warning("Refresh token reuse detected for user_id=%s", session.user_id)
            await self.auth_repo.revoke_all_user_sessions(session.user_id)
            await self.db.commit()
            raise AppException(
                code="REFRESH_REVOKED",
                message="Session is no longer valid. Please sign in again.",
                status_code=401,
            )

        if ensure_utc(session.expires_at) < now:
            session.revoked_at = now
            await self.db.commit()
            raise AppException(
                code="REFRESH_EXPIRED",
                message="Session expired. Please sign in again.",
                status_code=401,
            )

        user = await self.user_repo.get_by_id(session.user_id)
        if user is None or not user.is_active:
            raise AppException(
                code="USER_INVALID",
                message="User account unavailable.",
                status_code=401,
            )

        session.revoked_at = now
        return await self._issue_session(user, is_new_user=False, user_agent=user_agent)

    async def logout(self, raw_refresh_token: str | None) -> None:
        if not raw_refresh_token:
            return
        token_digest = hash_token(raw_refresh_token)
        session = await self.auth_repo.get_refresh_session_by_hash(token_digest)
        if session and session.revoked_at is None:
            session.revoked_at = utcnow()
            await self.db.commit()

    async def check_email(self, raw_email: str) -> CheckEmailResponse:
        normalized_email, meta = await verify_email_exists(raw_email, self.settings)
        existing = await self.user_repo.get_by_identifier("email", normalized_email)
        return CheckEmailResponse(
            email=normalized_email,
            exists=True,
            already_registered=existing is not None,
            mx_checked=meta["mx_checked"],
        )

    async def register_with_password(
        self,
        full_name: str,
        raw_email: str,
        raw_phone: str,
        password: str,
        user_agent: str | None = None,
    ) -> tuple[AuthTokenResponse, str]:
        clean_name = full_name.strip()
        if not clean_name:
            raise AppException(
                code="INVALID_NAME",
                message="Please enter your full name.",
                status_code=422,
            )

        normalized_email, _ = await verify_email_exists(raw_email, self.settings)
        normalized_phone = normalize_identifier("sms", raw_phone)

        existing = await self.user_repo.get_by_email_or_phone(
            email=normalized_email,
            phone=normalized_phone,
        )
        if existing is not None:
            raise AppException(
                code="ACCOUNT_EXISTS",
                message=(
                    "An account with this email ID or phone number already exists. "
                    "Please log in."
                ),
                status_code=409,
            )

        user = await self.user_repo.create_user_with_default_profile(
            full_name=clean_name,
            email=normalized_email,
            phone=normalized_phone,
            password_hash=hash_password(password),
        )
        auth_payload, raw_refresh = await self._issue_session(
            user,
            is_new_user=True,
            user_agent=user_agent,
        )
        email_status = await self.notifier.send_welcome_email(normalized_email, clean_name)
        auth_payload.email_notification_status = email_status
        return auth_payload, raw_refresh

    async def login_with_password(
        self,
        raw_identifier: str,
        password: str,
        user_agent: str | None = None,
    ) -> tuple[AuthTokenResponse, str]:
        cleaned = raw_identifier.strip()
        channel: Literal["email", "sms"] = "email" if "@" in cleaned else "sms"
        normalized_identifier = normalize_identifier(channel, cleaned)

        user = await self.user_repo.get_by_identifier(channel, normalized_identifier)
        if user is None or not verify_password(password, user.password_hash):
            raise AppException(
                code="INVALID_CREDENTIALS",
                message="Invalid email/phone number or password.",
                status_code=401,
            )

        if not user.is_active:
            raise AppException(
                code="USER_DISABLED",
                message="This account has been deactivated.",
                status_code=403,
            )

        user.last_login_at = utcnow()
        auth_payload, raw_refresh = await self._issue_session(
            user,
            is_new_user=False,
            user_agent=user_agent,
        )
        if user.email:
            email_status = await self.notifier.send_login_email(user.email, user.full_name)
            auth_payload.email_notification_status = email_status
        return auth_payload, raw_refresh

    async def reset_password(
        self,
        raw_email: str,
        raw_phone: str,
        new_password: str,
    ) -> ForgotPasswordResponse:
        normalized_email, _ = await verify_email_exists(raw_email, self.settings)
        normalized_phone = normalize_identifier("sms", raw_phone)

        user = await self.user_repo.get_by_identifier("email", normalized_email)
        if user is None or user.phone != normalized_phone:
            raise AppException(
                code="ACCOUNT_NOT_FOUND",
                message="No account found matching both this email ID and phone number.",
                status_code=404,
            )

        user.password_hash = hash_password(new_password)
        await self.auth_repo.revoke_all_user_sessions(user.id)
        await self.db.commit()

        email_status = await self.notifier.send_password_reset_email(
            normalized_email,
            user.full_name,
        )
        return ForgotPasswordResponse(
            email=normalized_email,
            email_notification_status=email_status,
        )

    async def _issue_session(
        self,
        user: User,
        is_new_user: bool,
        user_agent: str | None,
    ) -> tuple[AuthTokenResponse, str]:
        raw_refresh = generate_refresh_token()
        refresh_digest = hash_token(raw_refresh)
        expires_at = utcnow() + timedelta(days=self.settings.REFRESH_TOKEN_EXPIRE_DAYS)

        await self.auth_repo.create_refresh_session(
            user_id=user.id,
            token_hash=refresh_digest,
            expires_at=expires_at,
            user_agent=user_agent,
        )
        await self.db.commit()
        await self.db.refresh(user)

        access_token = create_access_token(str(user.id), self.settings)
        payload = AuthTokenResponse(
            access_token=access_token,
            expires_in_seconds=self.settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserSummary.model_validate(user),
            is_new_user=is_new_user,
        )
        return payload, raw_refresh
