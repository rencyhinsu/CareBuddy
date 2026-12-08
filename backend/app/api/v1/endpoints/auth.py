"""OTP authentication and session endpoints."""

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import limiter
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.schemas.auth import (
    AuthTokenResponse,
    CheckEmailPayload,
    CheckEmailResponse,
    ForgotPasswordPayload,
    ForgotPasswordResponse,
    LoginPayload,
    OtpRequestPayload,
    OtpRequestResponse,
    OtpVerifyPayload,
    RegisterPayload,
)
from app.schemas.common import ApiResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _set_refresh_cookie(response: Response, refresh_token: str, settings: Settings) -> None:
    response.set_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path=f"{settings.API_V1_PREFIX}/auth",
    )


def _clear_refresh_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        path=f"{settings.API_V1_PREFIX}/auth",
    )


@router.post("/check-email", response_model=ApiResponse[CheckEmailResponse])
@limiter.limit("15/minute")
async def check_email(
    request: Request,
    payload: CheckEmailPayload,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[CheckEmailResponse]:
    """Verify email syntax and domain MX deliverability."""
    service = AuthService(db, settings)
    result = await service.check_email(payload.email)
    return ApiResponse(data=result)


@router.post("/register", response_model=ApiResponse[AuthTokenResponse])
@limiter.limit("5/minute")
async def register(
    request: Request,
    response: Response,
    payload: RegisterPayload,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[AuthTokenResponse]:
    """Create a CareBuddy account after verifying email existence and send welcome email."""
    service = AuthService(db, settings)
    auth_payload, raw_refresh = await service.register_with_password(
        full_name=payload.full_name,
        raw_email=payload.email,
        raw_phone=payload.phone,
        password=payload.password,
        user_agent=request.headers.get("User-Agent"),
    )
    _set_refresh_cookie(response, raw_refresh, settings)
    return ApiResponse(data=auth_payload)


@router.post("/login", response_model=ApiResponse[AuthTokenResponse])
@limiter.limit("10/minute")
async def login(
    request: Request,
    response: Response,
    payload: LoginPayload,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[AuthTokenResponse]:
    """Authenticate with email/phone and password and send sign-in notification email."""
    service = AuthService(db, settings)
    auth_payload, raw_refresh = await service.login_with_password(
        raw_identifier=payload.identifier,
        password=payload.password,
        user_agent=request.headers.get("User-Agent"),
    )
    _set_refresh_cookie(response, raw_refresh, settings)
    return ApiResponse(data=auth_payload)


@router.post("/forgot-password", response_model=ApiResponse[ForgotPasswordResponse])
@limiter.limit("5/minute")
async def forgot_password(
    request: Request,
    payload: ForgotPasswordPayload,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[ForgotPasswordResponse]:
    """Reset account password after verifying registered email ID and phone number."""
    service = AuthService(db, settings)
    result = await service.reset_password(
        raw_email=payload.email,
        raw_phone=payload.phone,
        new_password=payload.new_password,
    )
    return ApiResponse(data=result)


@router.post("/otp/request", response_model=ApiResponse[OtpRequestResponse])
@limiter.limit("5/minute")
async def request_otp(
    request: Request,
    payload: OtpRequestPayload,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[OtpRequestResponse]:
    """Send a 6-digit verification code via Email (default) or SMS."""
    service = AuthService(db, settings)
    result = await service.request_otp(
        channel=payload.channel,
        raw_identifier=payload.identifier,
        purpose=payload.purpose,
    )
    return ApiResponse(data=result)


@router.post("/otp/verify", response_model=ApiResponse[AuthTokenResponse])
@limiter.limit("10/minute")
async def verify_otp(
    request: Request,
    response: Response,
    payload: OtpVerifyPayload,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[AuthTokenResponse]:
    """Verify an OTP code and issue an access token plus rotated refresh cookie."""
    service = AuthService(db, settings)
    user_agent = request.headers.get("User-Agent")
    auth_payload, raw_refresh = await service.verify_otp(
        channel=payload.channel,
        raw_identifier=payload.identifier,
        otp_code=payload.otp,
        full_name=payload.full_name,
        user_agent=user_agent,
    )
    _set_refresh_cookie(response, raw_refresh, settings)
    return ApiResponse(data=auth_payload)


@router.post("/refresh", response_model=ApiResponse[AuthTokenResponse])
async def refresh_session(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[AuthTokenResponse]:
    """Rotate the HttpOnly refresh token cookie and issue a fresh JWT access token."""
    raw_refresh = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    service = AuthService(db, settings)
    auth_payload, next_refresh = await service.refresh_session(
        raw_refresh,
        user_agent=request.headers.get("User-Agent"),
    )
    _set_refresh_cookie(response, next_refresh, settings)
    return ApiResponse(data=auth_payload)


@router.post("/logout", response_model=ApiResponse[dict[str, bool]])
async def logout(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[dict[str, bool]]:
    """Revoke the current refresh session and clear its cookie."""
    raw_refresh = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    service = AuthService(db, settings)
    await service.logout(raw_refresh)
    _clear_refresh_cookie(response, settings)
    return ApiResponse(data={"logged_out": True})
