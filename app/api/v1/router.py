"""
API Router v1 - Regroupe tous les endpoints
"""
from fastapi import APIRouter

from app.api.v1.endpoints import health, analyze, demo

api_router = APIRouter()

api_router.include_router(health.router, tags=["health"])
api_router.include_router(analyze.router, tags=["analyze"])
api_router.include_router(demo.router, tags=["demo"])