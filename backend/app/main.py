"""Main FastAPI application entry point for FoodERP."""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes import (
    audit,
    auth,
    boms,
    costings,
    customers,
    dashboard,
    expenses,
    health,
    inventory,
    invoices,
    packaging_materials,
    payments,
    productions,
    products,
    purchases,
    raw_materials,
    reports,
    sales,
    suppliers,
    units,
)

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("fooderp")

app = FastAPI(
    title="FoodERP Backend",
    description="Order-to-Audit System for a Small Food Manufacturer (NIT Tiruchirappalli CDI)",
    version="2.0.0",
)

# Configure CORS origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API v1 routes
api_prefix = "/api/v1"
app.include_router(health.router, prefix=api_prefix)
app.include_router(auth.router, prefix=api_prefix)
app.include_router(customers.router, prefix=api_prefix)
app.include_router(suppliers.router, prefix=api_prefix)
app.include_router(products.router, prefix=api_prefix)
app.include_router(raw_materials.router, prefix=api_prefix)
app.include_router(packaging_materials.router, prefix=api_prefix)
app.include_router(units.router, prefix=api_prefix)
app.include_router(inventory.router, prefix=api_prefix)
app.include_router(boms.router, prefix=api_prefix)
app.include_router(purchases.router, prefix=api_prefix)
app.include_router(productions.router, prefix=api_prefix)
app.include_router(sales.router, prefix=api_prefix)
app.include_router(invoices.router, prefix=api_prefix)
app.include_router(payments.router, prefix=api_prefix)
app.include_router(expenses.router, prefix=api_prefix)
app.include_router(costings.router, prefix=api_prefix)
app.include_router(dashboard.router, prefix=api_prefix)
app.include_router(reports.router, prefix=api_prefix)
app.include_router(audit.router, prefix=api_prefix)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint providing system metadata."""
    return {
        "app": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "version": "2.0.0",
        "docs": "/docs",
        "health": f"{api_prefix}/health",
        "db_health": f"{api_prefix}/health/db",
    }
