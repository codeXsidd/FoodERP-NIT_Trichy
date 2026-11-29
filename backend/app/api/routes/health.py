"""Health check API routes for FoodERP backend and database."""

import logging
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from app.db.session import check_database_connection

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    summary="Backend Health Check",
    description="Returns the operational status of the FoodERP backend service.",
)
async def get_backend_health():
    """Verify backend API service is running."""
    return {
        "status": "ok",
        "service": "FoodERP Backend",
    }


@router.get(
    "/db",
    summary="Database Health Check",
    description="Tests actual connectivity to the local SQLite database using SELECT 1.",
)
async def get_database_health():
    """Verify database connection with live query."""
    is_connected, error_message = check_database_connection()

    if not is_connected:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "error",
                "database": "disconnected",
                "message": error_message or "Database service is unavailable.",
            },
        )

    return {
        "status": "ok",
        "database": "connected",
    }
