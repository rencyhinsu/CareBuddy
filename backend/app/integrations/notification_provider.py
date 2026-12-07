"""OTP notification delivery via Email (default) or SMS."""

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
    """Dispatches OTP codes over Email or SMS with a dev-mode console fallback."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def send_otp(
        self,
        channel: Literal["email", "sms"],
        identifier: str,
        otp_code: str,
    ) -> None:
        if channel == "email":
            await self._send_email(identifier, otp_code)
            return
        await self._send_sms(identifier, otp_code)

    async def _send_email(self, recipient: str, otp_code: str) -> None:
        if not self.settings.SMTP_HOST:
            if self.settings.is_production:
                raise AppException(
                    code="EMAIL_PROVIDER_UNCONFIGURED",
                    message="Email delivery is not configured.",
                    status_code=503,
                )
            logger.info("[DEV EMAIL OTP] recipient=%s code=%s", recipient, otp_code)
            return

        msg = EmailMessage()
        msg["Subject"] = "Your CareBuddy verification code"
        msg["From"] = self.settings.SMTP_FROM_EMAIL
        msg["To"] = recipient
        msg.set_content(
            f"Your CareBuddy verification code is: {otp_code}\n\n"
            f"This code expires in {self.settings.OTP_EXPIRE_MINUTES} minutes. "
            "If you did not request this, you can safely ignore this email."
        )

        def _smtp_send() -> None:
            with smtplib.SMTP(self.settings.SMTP_HOST, self.settings.SMTP_PORT, timeout=10) as smtp:
                smtp.starttls()
                if self.settings.SMTP_USERNAME:
                    smtp.login(self.settings.SMTP_USERNAME, self.settings.SMTP_PASSWORD)
                smtp.send_message(msg)

        await asyncio.to_thread(_smtp_send)

    async def _send_sms(self, phone: str, otp_code: str) -> None:
        if not self.settings.SMS_WEBHOOK_URL:
            if self.settings.is_production:
                raise AppException(
                    code="SMS_PROVIDER_UNCONFIGURED",
                    message="SMS delivery is not configured.",
                    status_code=503,
                )
            logger.info("[DEV SMS OTP] recipient=%s code=%s", phone, otp_code)
            return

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
