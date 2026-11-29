"""Inventory Ledger, Stock Valuations, and Adjustments API routes."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_storekeeper
from app.db.session import get_db
from app.models.inventory import InventoryLedger
from app.models.master import PackagingMaterial, Product, RawMaterial
from app.models.user import User
from app.schemas.inventory import (
    InventoryLedgerResponse,
    StockAdjustmentCreate,
    StockValuationSummary,
)
from app.services.inventory_service import record_stock_movement

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("/ledger", response_model=List[InventoryLedgerResponse])
def get_inventory_ledger(
    item_type: Optional[str] = Query(None),
    transaction_type: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve immutable stock movement ledger entries."""
    query = db.query(InventoryLedger)
    if item_type:
        query = query.filter(InventoryLedger.item_type == item_type)
    if transaction_type:
        query = query.filter(InventoryLedger.transaction_type == transaction_type)
    return query.order_by(InventoryLedger.id.desc()).limit(limit).all()


@router.post("/adjust", response_model=InventoryLedgerResponse, status_code=status.HTTP_201_CREATED)
def record_stock_adjustment(
    data: StockAdjustmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_storekeeper),
):
    """Record an authorized manual stock adjustment."""
    qty_in = data.quantity if data.adjustment_type == "ADD" else 0.0
    qty_out = data.quantity if data.adjustment_type == "DEDUCT" else 0.0

    # Determine unit cost
    unit_cost = 0.0
    if data.item_type == "raw_material":
        rm = db.query(RawMaterial).filter(RawMaterial.id == data.item_id).first()
        unit_cost = rm.average_cost if rm else 0.0
    elif data.item_type == "packaging":
        pm = db.query(PackagingMaterial).filter(PackagingMaterial.id == data.item_id).first()
        unit_cost = pm.purchase_cost if pm else 0.0
    elif data.item_type == "finished_good":
        fg = db.query(Product).filter(Product.id == data.item_id).first()
        unit_cost = fg.selling_price * 0.6 if fg else 0.0

    entry = record_stock_movement(
        db=db,
        item_type=data.item_type,
        item_id=data.item_id,
        transaction_type="STOCK_ADJUSTMENT",
        quantity_in=qty_in,
        quantity_out=qty_out,
        unit_cost=unit_cost,
        created_by=current_user.username,
        notes=f"Adjustment: {data.reason}",
    )
    db.commit()
    return entry


@router.get("/valuation", response_model=StockValuationSummary)
def get_inventory_valuation(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Calculate total real inventory valuation from current master balances."""
    raw_materials = db.query(RawMaterial).filter(RawMaterial.status == "ACTIVE").all()
    rm_val = sum(r.current_stock * r.average_cost for r in raw_materials)

    pack_materials = db.query(PackagingMaterial).filter(PackagingMaterial.status == "ACTIVE").all()
    pm_val = sum(p.current_stock * p.purchase_cost for p in pack_materials)

    products = db.query(Product).filter(Product.status == "ACTIVE").all()
    fg_val = sum(prod.current_stock * (prod.selling_price * 0.6) for prod in products)

    low_rm = sum(1 for r in raw_materials if r.current_stock <= r.min_stock)
    low_pm = sum(1 for p in pack_materials if p.current_stock <= p.min_stock)
    low_fg = sum(1 for prod in products if prod.current_stock <= prod.min_stock)

    total_val = round(rm_val + pm_val + fg_val, 2)
    return {
        "raw_materials_value": round(rm_val, 2),
        "packaging_materials_value": round(pm_val, 2),
        "finished_goods_value": round(fg_val, 2),
        "total_inventory_value": total_val,
        "low_stock_count": low_rm + low_pm + low_fg,
    }


@router.get("/low-stock")
def get_low_stock_items(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[Dict[str, Any]]:
    """List all inventory items currently below minimum stock threshold."""
    items = []
    for r in db.query(RawMaterial).filter(RawMaterial.current_stock <= RawMaterial.min_stock).all():
        items.append({
            "type": "Raw Material",
            "id": r.id,
            "code": r.code,
            "name": r.name,
            "current_stock": r.current_stock,
            "min_stock": r.min_stock,
            "unit": r.base_unit,
        })
    for p in db.query(PackagingMaterial).filter(PackagingMaterial.current_stock <= PackagingMaterial.min_stock).all():
        items.append({
            "type": "Packaging Material",
            "id": p.id,
            "code": p.code,
            "name": p.name,
            "current_stock": p.current_stock,
            "min_stock": p.min_stock,
            "unit": p.unit,
        })
    for prod in db.query(Product).filter(Product.current_stock <= Product.min_stock).all():
        items.append({
            "type": "Finished Good",
            "id": prod.id,
            "code": prod.code,
            "name": prod.name,
            "current_stock": prod.current_stock,
            "min_stock": prod.min_stock,
            "unit": prod.unit,
        })
    return items
