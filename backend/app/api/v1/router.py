"""Top-level router for API v1."""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, chat, health, places, profiles, users, vaccines

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(profiles.router)
api_router.include_router(chat.router)
api_router.include_router(vaccines.router)
api_router.include_router(places.router)
