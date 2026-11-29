"""Bill of Materials (BOM) management API routes."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_production
from app.db.session import get_db
from app.models.bom import BOM, BOMItem
from app.models.master import PackagingMaterial, Product, RawMaterial
from app.models.user import User
from app.schemas.bom import BOMCreate, BOMResponse
from app.services.audit_service import log_audit

router = APIRouter(prefix="/boms", tags=["Bill of Materials"])


@router.get("", response_model=List[BOMResponse])
def list_boms(
    product_id: Optional[int] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(BOM)
    if product_id:
        query = query.filter(BOM.product_id == product_id)
    if is_active is not None:
        query = query.filter(BOM.is_active == is_active)
    return query.order_by(BOM.id.desc()).all()


@router.post("", response_model=BOMResponse, status_code=status.HTTP_201_CREATED)
def create_bom(
    data: BOMCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_production),
):
    """Create a new versioned Bill of Materials."""
    product = db.query(Product).filter(Product.id == data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # If this BOM is marked active, retire previous active versions
    if data.is_active:
        db.query(BOM).filter(BOM.product_id == data.product_id, BOM.is_active == True).update({"is_active": False})

    # Calculate standard cost from ingredients
    total_std_cost = 0.0
    bom_items = []
    for item in data.items:
        std_cost = 0.0
        if item.item_type == "raw_material" and item.raw_material_id:
            rm = db.query(RawMaterial).filter(RawMaterial.id == item.raw_material_id).first()
            if rm:
                std_cost = round(item.quantity * rm.average_cost, 2)
        elif item.item_type == "packaging" and item.packaging_material_id:
            pm = db.query(PackagingMaterial).filter(PackagingMaterial.id == item.packaging_material_id).first()
            if pm:
                std_cost = round(item.quantity * pm.purchase_cost, 2)

        total_std_cost += std_cost
        bom_items.append(
            BOMItem(
                item_type=item.item_type,
                raw_material_id=item.raw_material_id,
                packaging_material_id=item.packaging_material_id,
                quantity=item.quantity,
                unit=item.unit,
                standard_cost=std_cost,
            )
        )

    # Cost per unit yield with standard wastage
    cost_per_yield = total_std_cost / max(data.expected_yield, 1.0)
    final_std_cost = round(cost_per_yield * (1 + (data.standard_wastage_pct / 100)), 2)

    bom = BOM(
        product_id=data.product_id,
        version=data.version,
        expected_yield=data.expected_yield,
        standard_wastage_pct=data.standard_wastage_pct,
        standard_cost=final_std_cost,
        is_active=data.is_active,
        notes=data.notes,
        items=bom_items,
    )
    db.add(bom)
    db.commit()
    db.refresh(bom)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_BOM",
        module="BOM",
        entity_type="BOM",
        entity_id=bom.id,
        new_values={"product_id": bom.product_id, "version": bom.version, "standard_cost": final_std_cost},
    )
    db.commit()
    return bom


@router.get("/{bom_id}", response_model=BOMResponse)
def get_bom(
    bom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bom = db.query(BOM).filter(BOM.id == bom_id).first()
    if not bom:
        raise HTTPException(status_code=404, detail="BOM not found")
    return bom
