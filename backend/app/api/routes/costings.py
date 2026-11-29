"""Production Costing and Variance Analytics API routes."""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user
from app.db.session import get_db
from app.models.finance import ProductionCosting
from app.models.user import User
from app.schemas.finance import ProductionCostingResponse

router = APIRouter(prefix="/costings", tags=["Production Costing"])


@router.get("", response_model=List[ProductionCostingResponse])
def list_production_costings(
    product_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List production cost calculations with variance analysis."""
    query = db.query(ProductionCosting)
    if product_id:
        query = query.filter(ProductionCosting.product_id == product_id)
    return query.order_by(ProductionCosting.id.desc()).all()
