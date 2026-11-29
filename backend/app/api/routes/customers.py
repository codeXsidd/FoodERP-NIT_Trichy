"""Customer master management API routes."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_salesman
from app.db.session import get_db
from app.models.master import Customer
from app.models.user import User
from app.schemas.master import CustomerCreate, CustomerResponse, CustomerUpdate
from app.services.audit_service import log_audit

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("", response_model=List[CustomerResponse])
def list_customers(
    search: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List customers with search and filter."""
    query = db.query(Customer)
    if search:
        query = query.filter(
            (Customer.name.ilike(f"%{search}%"))
            | (Customer.code.ilike(f"%{search}%"))
            | (Customer.phone.ilike(f"%{search}%"))
        )
    if status_filter:
        query = query.filter(Customer.status == status_filter)
    return query.order_by(Customer.name.asc()).all()


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(
    data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_salesman),
):
    """Create a new customer."""
    if db.query(Customer).filter(Customer.code == data.code).first():
        raise HTTPException(status_code=400, detail=f"Customer code '{data.code}' already exists")

    customer = Customer(
        **data.model_dump(),
        current_balance=data.opening_balance,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_CUSTOMER",
        module="MASTER_DATA",
        entity_type="Customer",
        entity_id=customer.id,
        new_values=data.model_dump(),
    )
    db.commit()
    return customer


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get single customer details."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_salesman),
):
    """Update customer record."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)

    log_audit(
        db=db,
        username=current_user.username,
        action="UPDATE_CUSTOMER",
        module="MASTER_DATA",
        entity_type="Customer",
        entity_id=customer.id,
        new_values=update_dict,
    )
    db.commit()
    return customer
