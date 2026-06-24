"""
Health Check Endpoint
"""
from fastapi import APIRouter
from datetime import datetime
from app.config import settings

router = APIRouter()

@router.get("/health", response_model=dict)
async def health_check():
    """Vérifier l'état de l'API"""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "groq_available": settings.groq_available,
        "debug": settings.DEBUG,
        "timestamp": datetime.now().isoformat()
    }