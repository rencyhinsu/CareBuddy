"""Email and SMS notification delivery for CareBuddy."""

import asyncio
import logging
import smtplib
from email.message import EmailMessage
from typing import Literal

import httpx

from app.core.config import Settings
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


class OtpNotificationProvider:
    """Dispatches OTP and account activity emails/SMS with dev-mode console fallback."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def send_otp(
        self,
        channel: Literal["email", "sms"],
        identifier: str,
        otp_code: str,
    ) -> str:
        if channel == "email":
            subject = "Your CareBuddy verification code"
            body = (
                f"Your CareBuddy verification code is: {otp_code}\n\n"
                f"This code expires in {self.settings.OTP_EXPIRE_MINUTES} minutes. "
                "If you did not request this, you can safely ignore this email."
            )
            return await self._dispatch_email(identifier, subject, body, fail_if_unconfigured=True)
        return await self._send_sms(identifier, otp_code)

    async def send_welcome_email(self, recipient: str, full_name: str | None) -> str:
        """Send welcome email after account creation. Returns 'sent' | 'dev_console' | 'failed'."""
        greeting_name = full_name or "there"
        subject = "Welcome to CareBuddy — Thank you for joining!"
        body = (
            f"Hello {greeting_name},\n\n"
            "Thank you for creating your CareBuddy account!\n\n"
            "Your personal Care Profile is ready. You can now manage health information, "
            "medications, vitals, and family care records in one place.\n\n"
            "Warm regards,\n"
            "The CareBuddy Team"
        )
        return await self._send_account_email(recipient, subject, body)

    async def send_login_email(self, recipient: str, full_name: str | None) -> str:
        """Send sign-in confirmation email. Returns 'sent' | 'dev_console' | 'failed'."""
        greeting_name = full_name or "there"
        subject = "Thank you for visiting CareBuddy"
        body = (
            f"Hello {greeting_name},\n\n"
            "Thank you for visiting CareBuddy! You have just signed in to your account.\n\n"
            "If this was you, no further action is needed. If you did not sign in, "
            "please reset your password right away.\n\n"
            "Warm regards,\n"
            "The CareBuddy Team"
        )
        return await self._send_account_email(recipient, subject, body)

    async def send_password_reset_otp(
        self,
        recipient: str,
        full_name: str | None,
        otp_code: str,
    ) -> str:
        """Send 6-digit password reset OTP email."""
        greeting_name = full_name or "there"
        subject = "CareBuddy — Your password reset code"
        body = (
            f"Hello {greeting_name},\n\n"
            f"Your CareBuddy password reset verification code is: {otp_code}\n\n"
            f"This code expires in {self.settings.OTP_EXPIRE_MINUTES} minutes. "
            "If you did not request a password reset, you can safely ignore this email.\n\n"
            "Warm regards,\n"
            "The CareBuddy Team"
        )
        return await self._dispatch_email(recipient, subject, body, fail_if_unconfigured=True)

    async def send_password_reset_email(self, recipient: str, full_name: str | None) -> str:
        """Send confirmation email after password reset."""
        greeting_name = full_name or "there"
        subject = "CareBuddy — Your password was updated"
        body = (
            f"Hello {greeting_name},\n\n"
            "Your CareBuddy account password has been successfully updated.\n\n"
            "Thank you for using CareBuddy!\n"
            "The CareBuddy Team"
        )
        return await self._send_account_email(recipient, subject, body)

    async def _send_account_email(self, recipient: str, subject: str, body: str) -> str:
        try:
            return await self._dispatch_email(recipient, subject, body, fail_if_unconfigured=False)
        except Exception as exc:
            logger.error("Failed to send account email to %s: %s", recipient, exc)
            return "failed"

    async def _dispatch_email(
        self,
        recipient: str,
        subject: str,
        body: str,
        fail_if_unconfigured: bool = True,
    ) -> str:
        if not self.settings.SMTP_HOST:
            if fail_if_unconfigured and self.settings.is_production:
                raise AppException(
                    code="EMAIL_PROVIDER_UNCONFIGURED",
                    message="Email delivery is not configured.",
                    status_code=503,
                )
            logger.info("[DEV EMAIL] to=%s subject=%r\n%s", recipient, subject, body)
            return "dev_console"

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.settings.SMTP_FROM_EMAIL
        msg["To"] = recipient
        msg.set_content(body)

        def _smtp_send() -> None:
            password = self.settings.SMTP_PASSWORD
            if "gmail.com" in self.settings.SMTP_HOST.lower():
                password = password.replace(" ", "")
            with smtplib.SMTP(self.settings.SMTP_HOST, self.settings.SMTP_PORT, timeout=10) as smtp:
                smtp.starttls()
                if self.settings.SMTP_USERNAME:
                    smtp.login(self.settings.SMTP_USERNAME, password)
                smtp.send_message(msg)

        try:
            await asyncio.to_thread(_smtp_send)
            return "sent"
        except smtplib.SMTPAuthenticationError as exc:
            logger.warning("SMTP authentication failed: %s", exc)
            if not fail_if_unconfigured:
                return "failed"
            raise AppException(
                code="EMAIL_DELIVERY_FAILED",
                message=(
                    "Email server rejected SMTP credentials. Update SMTP_USERNAME and a valid "
                    "Gmail App Password in backend/.env."
                ),
                status_code=502,
            ) from exc
        except (smtplib.SMTPException, OSError, TimeoutError) as exc:
            logger.warning(
                "SMTP email delivery failed (%s: %s). Verify SMTP settings in backend/.env.",
                type(exc).__name__,
                exc,
            )
            if not fail_if_unconfigured:
                return "failed"
            raise AppException(
                code="EMAIL_DELIVERY_FAILED",
                message=(
                    "Unable to deliver email verification code via SMTP. Check SMTP settings "
                    "(and Gmail App Password) in backend/.env."
                ),
                status_code=502,
            ) from exc

    async def _send_sms(self, phone: str, otp_code: str) -> str:
        if not self.settings.SMS_WEBHOOK_URL:
            if self.settings.is_production:
                raise AppException(
                    code="SMS_PROVIDER_UNCONFIGURED",
                    message="SMS delivery is not configured.",
                    status_code=503,
                )
            logger.info("[DEV SMS OTP] recipient=%s code=%s", phone, otp_code)
            return "dev_console"

        headers = {}
        if self.settings.SMS_API_KEY:
            headers["Authorization"] = f"Bearer {self.settings.SMS_API_KEY}"

        payload = {
            "to": phone,
            "message": (
                f"Your CareBuddy verification code is {otp_code}. "
                f"Valid for {self.settings.OTP_EXPIRE_MINUTES} minutes."
            ),
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                self.settings.SMS_WEBHOOK_URL,
                json=payload,
                headers=headers,
            )
            if response.status_code >= 400:
                logger.error("SMS provider failed with status=%s", response.status_code)
                raise AppException(
                    code="SMS_DELIVERY_FAILED",
                    message="Unable to deliver SMS verification code right now.",
                    status_code=502,
                )
        return "sent"
