"""Health endpoints for the API process and local SQLite database."""

from fastapi import APIRouter, HTTPException, status

from app.core.config import settings
from app.db.session import check_database_connection

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", summary="Backend health")
def get_health() -> dict[str, str]:
    return {"status": "ok", "service": f"{settings.app_name} Backend"}


@router.get("/db", summary="Local SQLite database health")
def get_database_health() -> dict[str, str]:
    connected, _safe_message = check_database_connection()
    if not connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": "error", "database": "disconnected"},
        )
    return {"status": "ok", "database": "connected"}
