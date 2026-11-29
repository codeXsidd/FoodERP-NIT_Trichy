"""Raw Materials Master API routes."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_store_or_prod
from app.db.session import get_db
from app.models.master import RawMaterial
from app.models.user import User
from app.schemas.master import RawMaterialCreate, RawMaterialResponse, RawMaterialUpdate
from app.services.audit_service import log_audit
from app.services.inventory_service import record_stock_movement

router = APIRouter(prefix="/raw-materials", tags=["Raw Materials"])


@router.get("", response_model=List[RawMaterialResponse])
def list_raw_materials(
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(RawMaterial)
    if search:
        query = query.filter((RawMaterial.name.ilike(f"%{search}%")) | (RawMaterial.code.ilike(f"%{search}%")))
    if category:
        query = query.filter(RawMaterial.category == category)
    if status_filter:
        query = query.filter(RawMaterial.status == status_filter)
    return query.order_by(RawMaterial.name.asc()).all()


@router.post("", response_model=RawMaterialResponse, status_code=status.HTTP_201_CREATED)
def create_raw_material(
    data: RawMaterialCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_store_or_prod),
):
    if db.query(RawMaterial).filter(RawMaterial.code == data.code).first():
        raise HTTPException(status_code=400, detail=f"Material code '{data.code}' already exists")

    data_dict = data.model_dump()
    opening_stock = data_dict.pop("opening_stock", 0.0)

    material = RawMaterial(**data_dict, current_stock=0.0)
    db.add(material)
    db.commit()
    db.refresh(material)

    if opening_stock > 0:
        record_stock_movement(
            db=db,
            item_type="raw_material",
            item_id=material.id,
            transaction_type="OPENING_STOCK",
            quantity_in=opening_stock,
            quantity_out=0.0,
            unit_cost=material.average_cost,
            created_by=current_user.username,
            notes="Opening stock entry",
        )
        db.commit()
        db.refresh(material)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_RAW_MATERIAL",
        module="MASTER_DATA",
        entity_type="RawMaterial",
        entity_id=material.id,
        new_values=data.model_dump(),
    )
    db.commit()
    return material


@router.get("/{material_id}", response_model=RawMaterialResponse)
def get_raw_material(
    material_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    material = db.query(RawMaterial).filter(RawMaterial.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Raw material not found")
    return material


@router.put("/{material_id}", response_model=RawMaterialResponse)
def update_raw_material(
    material_id: int,
    data: RawMaterialUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_store_or_prod),
):
    material = db.query(RawMaterial).filter(RawMaterial.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Raw material not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(material, field, value)

    db.commit()
    db.refresh(material)

    log_audit(
        db=db,
        username=current_user.username,
        action="UPDATE_RAW_MATERIAL",
        module="MASTER_DATA",
        entity_type="RawMaterial",
        entity_id=material.id,
        new_values=update_dict,
    )
    db.commit()
    return material
