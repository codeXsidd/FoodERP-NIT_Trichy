"""Sales Order Management API routes."""

import uuid
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_admin, require_salesman
from app.db.session import get_db
from app.models.master import Customer, Product
from app.models.sales import SalesOrder, SalesOrderItem
from app.models.user import User, UserRole
from app.schemas.sales import SalesOrderCreate, SalesOrderResponse
from app.services.audit_service import log_audit

router = APIRouter(prefix="/sales", tags=["Sales Orders"])


@router.get("", response_model=List[SalesOrderResponse])
def list_sales_orders(
    customer_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(SalesOrder)
    # Salesman can only see their own orders unless Admin or Accountant
    if current_user.role == UserRole.SALESMAN:
        query = query.filter(SalesOrder.salesman_id == current_user.id)
    if customer_id:
        query = query.filter(SalesOrder.customer_id == customer_id)
    if status_filter:
        query = query.filter(SalesOrder.status == status_filter)
    return query.order_by(SalesOrder.id.desc()).all()


@router.post("", response_model=SalesOrderResponse, status_code=status.HTTP_201_CREATED)
def create_sales_order(
    data: SalesOrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_salesman),
):
    customer = db.query(Customer).filter(Customer.id == data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    order_num = f"SO-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    subtotal = 0.0
    discount_total = 0.0
    tax_total = 0.0
    items = []

    for item in data.items:
        prod = db.query(Product).filter(Product.id == item.product_id).first()
        if not prod:
            raise HTTPException(status_code=404, detail=f"Product ID {item.product_id} not found")

        line_sub = round(item.quantity * item.unit_price, 2)
        disc_val = round(line_sub * (item.discount_pct / 100), 2)
        taxable = line_sub - disc_val
        line_tax = round(taxable * (item.tax_rate / 100), 2)

        subtotal += line_sub
        discount_total += disc_val
        tax_total += line_tax

        items.append(
            SalesOrderItem(
                product_id=item.product_id,
                quantity=item.quantity,
                dispatched_quantity=0.0,
                unit_price=item.unit_price,
                discount_pct=item.discount_pct,
                tax_rate=item.tax_rate,
                tax_amount=line_tax,
                total_amount=round(taxable + line_tax, 2),
            )
        )

    order = SalesOrder(
        order_number=order_num,
        customer_id=data.customer_id,
        salesman_id=current_user.id,
        required_date=data.required_date,
        delivery_address=data.delivery_address,
        status="DRAFT",
        subtotal=round(subtotal, 2),
        discount_amount=round(discount_total, 2),
        tax_amount=round(tax_total, 2),
        total_amount=round(subtotal - discount_total + tax_total, 2),
        notes=data.notes,
        created_by=current_user.username,
        items=items,
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_SALES_ORDER",
        module="SALES",
        entity_type="SalesOrder",
        entity_id=order.id,
        new_values={"order_number": order.order_number, "total_amount": order.total_amount},
    )
    db.commit()
    return order


@router.post("/{order_id}/submit", response_model=SalesOrderResponse)
def submit_sales_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_salesman),
):
    order = db.query(SalesOrder).filter(SalesOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status != "DRAFT":
        raise HTTPException(status_code=400, detail=f"Cannot submit order with status '{order.status}'")

    order.status = "PENDING_APPROVAL"
    db.commit()
    db.refresh(order)
    return order


@router.get("/{order_id}/stock-check")
def check_sales_order_stock(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Show finished-goods availability before an admin approves an order."""
    order = db.query(SalesOrder).filter(SalesOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if current_user.role == UserRole.SALESMAN and order.salesman_id != current_user.id:
        raise HTTPException(status_code=403, detail="Salesmen can only check their own orders")

    items = []
    for order_item in order.items:
        product = db.query(Product).filter(Product.id == order_item.product_id).first()
        if product is None:
            raise HTTPException(status_code=404, detail=f"Product ID {order_item.product_id} not found")
        remaining_required = max(order_item.quantity - order_item.dispatched_quantity, 0.0)
        available = product.current_stock
        items.append({
            "product_id": product.id,
            "product_name": product.name,
            "requested_quantity": remaining_required,
            "available_quantity": available,
            "shortage_quantity": round(max(remaining_required - available, 0.0), 3),
            "sufficient": available >= remaining_required,
            "unit": product.unit,
        })
    return {
        "order_id": order.id,
        "sufficient": all(item["sufficient"] for item in items),
        "items": items,
    }


@router.post("/{order_id}/approve", response_model=SalesOrderResponse)
def approve_sales_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    order = db.query(SalesOrder).filter(SalesOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status not in ["DRAFT", "PENDING_APPROVAL", "SUBMITTED"]:
        raise HTTPException(status_code=400, detail=f"Cannot approve order with status '{order.status}'")

    order.status = "APPROVED"
    order.approved_by = current_user.username
    db.commit()
    db.refresh(order)

    log_audit(
        db=db,
        username=current_user.username,
        action="APPROVE_SALES_ORDER",
        module="SALES",
        entity_type="SalesOrder",
        entity_id=order.id,
        notes=f"Order {order.order_number} approved",
    )
    db.commit()
    return order
