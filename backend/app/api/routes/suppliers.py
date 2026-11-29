"""Supplier master management API routes."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_storekeeper
from app.db.session import get_db
from app.models.master import Supplier
from app.models.user import User
from app.schemas.master import SupplierCreate, SupplierResponse, SupplierUpdate
from app.services.audit_service import log_audit

router = APIRouter(prefix="/suppliers", tags=["Suppliers"])


@router.get("", response_model=List[SupplierResponse])
def list_suppliers(
    search: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List suppliers with filtering."""
    query = db.query(Supplier)
    if search:
        query = query.filter(
            (Supplier.name.ilike(f"%{search}%"))
            | (Supplier.code.ilike(f"%{search}%"))
            | (Supplier.phone.ilike(f"%{search}%"))
        )
    if status_filter:
        query = query.filter(Supplier.status == status_filter)
    return query.order_by(Supplier.name.asc()).all()


@router.post("", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
def create_supplier(
    data: SupplierCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_storekeeper),
):
    """Create a new supplier."""
    if db.query(Supplier).filter(Supplier.code == data.code).first():
        raise HTTPException(status_code=400, detail=f"Supplier code '{data.code}' already exists")

    supplier = Supplier(
        **data.model_dump(),
        current_balance=data.opening_balance,
    )
    db.add(supplier)
    db.commit()
    db.refresh(supplier)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_SUPPLIER",
        module="MASTER_DATA",
        entity_type="Supplier",
        entity_id=supplier.id,
        new_values=data.model_dump(),
    )
    db.commit()
    return supplier


@router.get("/{supplier_id}", response_model=SupplierResponse)
def get_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get supplier details."""
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return supplier


@router.put("/{supplier_id}", response_model=SupplierResponse)
def update_supplier(
    supplier_id: int,
    data: SupplierUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_storekeeper),
):
    """Update supplier record."""
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(supplier, field, value)

    db.commit()
    db.refresh(supplier)

    log_audit(
        db=db,
        username=current_user.username,
        action="UPDATE_SUPPLIER",
        module="MASTER_DATA",
        entity_type="Supplier",
        entity_id=supplier.id,
        new_values=update_dict,
    )
    db.commit()
    return supplier
