"""Payments, Receipts, and Financial Ledger API routes."""

import uuid
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_accountant
from app.db.session import get_db
from app.models.finance import Payment
from app.models.invoice import Invoice
from app.models.master import Customer, Supplier
from app.models.user import User
from app.schemas.finance import PaymentCreate, PaymentResponse
from app.services.audit_service import log_audit

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.get("", response_model=List[PaymentResponse])
def list_payments(
    payment_type: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Payment)
    if payment_type:
        query = query.filter(Payment.payment_type == payment_type)
    return query.order_by(Payment.id.desc()).limit(limit).all()


@router.post("", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def record_payment(
    data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_accountant),
):
    """Record customer payment receipt or supplier payout, updating outstanding balances atomically."""
    payment_num = f"PAY-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"
    entity_name = ""

    if data.payment_type == "CUSTOMER_RECEIPT":
        customer = db.query(Customer).filter(Customer.id == data.entity_id).with_for_update().first()
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        entity_name = customer.name

        # Deduct customer outstanding balance
        customer.current_balance = round(customer.current_balance - data.amount, 2)

        # Allocate to invoice if provided
        if data.invoice_id:
            inv = db.query(Invoice).filter(Invoice.id == data.invoice_id).with_for_update().first()
            if inv:
                inv.paid_amount = round(inv.paid_amount + data.amount, 2)
                inv.outstanding_amount = round(max(0.0, inv.total_amount - inv.paid_amount), 2)
                if inv.outstanding_amount == 0.0:
                    inv.status = "PAID"
                else:
                    inv.status = "PARTIALLY_PAID"

    elif data.payment_type == "SUPPLIER_PAYMENT":
        supplier = db.query(Supplier).filter(Supplier.id == data.entity_id).with_for_update().first()
        if not supplier:
            raise HTTPException(status_code=404, detail="Supplier not found")
        entity_name = supplier.name

        # Deduct amount owed to supplier
        supplier.current_balance = round(supplier.current_balance - data.amount, 2)

    else:
        raise HTTPException(status_code=400, detail="Invalid payment_type")

    payment = Payment(
        payment_number=payment_num,
        payment_type=data.payment_type,
        entity_id=data.entity_id,
        entity_name=entity_name,
        invoice_id=data.invoice_id,
        po_id=data.po_id,
        amount=data.amount,
        payment_mode=data.payment_mode,
        reference_no=data.reference_no,
        notes=data.notes,
        created_by=current_user.username,
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    log_audit(
        db=db,
        username=current_user.username,
        action="RECORD_PAYMENT",
        module="FINANCE",
        entity_type="Payment",
        entity_id=payment.id,
        new_values={
            "payment_number": payment.payment_number,
            "type": payment.payment_type,
            "amount": payment.amount,
            "entity": entity_name,
        },
    )
    db.commit()
    return payment
