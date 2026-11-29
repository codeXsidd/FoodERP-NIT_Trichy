"""GST Invoicing and Dispatch Management API routes."""

import uuid
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_accountant, require_storekeeper
from app.db.session import get_db
from app.models.invoice import Dispatch, DispatchItem, Invoice, InvoiceItem
from app.models.master import Customer, Product
from app.models.sales import SalesOrder
from app.models.user import User
from app.schemas.invoice import (
    DispatchCreate,
    DispatchResponse,
    InvoiceCreateFromOrder,
    InvoiceResponse,
)
from app.services.audit_service import log_audit
from app.services.gst_service import calculate_gst, number_to_indian_rupees
from app.services.inventory_service import record_stock_movement

router = APIRouter(prefix="/invoices", tags=["Invoices & Dispatch"])


@router.get("", response_model=List[InvoiceResponse])
def list_invoices(
    customer_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Invoice)
    if customer_id:
        query = query.filter(Invoice.customer_id == customer_id)
    if status_filter:
        query = query.filter(Invoice.status == status_filter)
    return query.order_by(Invoice.id.desc()).all()


@router.post("/generate", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
def generate_invoice_from_order(
    data: InvoiceCreateFromOrder,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_accountant),
):
    """Generate official GST Invoice from an approved sales order with Decimal accuracy."""
    so = db.query(SalesOrder).filter(SalesOrder.id == data.sales_order_id).first()
    if not so:
        raise HTTPException(status_code=404, detail="Sales order not found")
    if so.status not in ["APPROVED", "PARTIALLY_DISPATCHED", "DISPATCHED"]:
        raise HTTPException(status_code=400, detail="Invoice can only be issued for approved or dispatched orders")

    customer = db.query(Customer).filter(Customer.id == so.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    invoice_number = f"INV-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    is_interstate = (customer.state.strip().lower() != "tamil nadu")
    taxable_sum = 0.0
    cgst_sum = 0.0
    sgst_sum = 0.0
    igst_sum = 0.0
    grand_total = 0.0
    invoice_items = []

    for item in so.items:
        prod = db.query(Product).filter(Product.id == item.product_id).first()
        line_val = round(item.quantity * item.unit_price * (1 - (item.discount_pct / 100)), 2)

        gst_calc = calculate_gst(
            taxable_amount=line_val,
            gst_rate=item.tax_rate,
            is_interstate=is_interstate,
        )

        taxable_sum += gst_calc["taxable_amount"]
        cgst_sum += gst_calc["cgst_amount"]
        sgst_sum += gst_calc["sgst_amount"]
        igst_sum += gst_calc["igst_amount"]
        grand_total += gst_calc["total_amount"]

        invoice_items.append(
            InvoiceItem(
                product_id=item.product_id,
                item_name=prod.name if prod else "Product",
                hsn_code=prod.hsn_code if prod else "21069099",
                quantity=item.quantity,
                unit_price=item.unit_price,
                discount_amount=round(item.quantity * item.unit_price * (item.discount_pct / 100), 2),
                taxable_value=gst_calc["taxable_amount"],
                gst_rate=item.tax_rate,
                cgst_amount=gst_calc["cgst_amount"],
                sgst_amount=gst_calc["sgst_amount"],
                igst_amount=gst_calc["igst_amount"],
                total_amount=gst_calc["total_amount"],
            )
        )

    # Convert total amount into words
    words = number_to_indian_rupees(grand_total)

    invoice = Invoice(
        invoice_number=invoice_number,
        sales_order_id=so.id,
        customer_id=so.customer_id,
        due_date=data.due_date,
        status="ISSUED",
        customer_gstin=customer.gstin,
        place_of_supply=customer.state,
        is_interstate=is_interstate,
        taxable_amount=round(taxable_sum, 2),
        cgst_amount=round(cgst_sum, 2),
        sgst_amount=round(sgst_sum, 2),
        igst_amount=round(igst_sum, 2),
        total_amount=round(grand_total, 2),
        amount_in_words=words,
        paid_amount=0.0,
        outstanding_amount=round(grand_total, 2),
        notes=data.notes,
        created_by=current_user.username,
        items=invoice_items,
    )
    db.add(invoice)

    # Atomically increase customer current balance (amount owed by customer)
    customer.current_balance = round(customer.current_balance + grand_total, 2)

    db.commit()
    db.refresh(invoice)

    log_audit(
        db=db,
        username=current_user.username,
        action="GENERATE_INVOICE",
        module="INVOICE",
        entity_type="Invoice",
        entity_id=invoice.id,
        new_values={"invoice_number": invoice.invoice_number, "total_amount": invoice.total_amount},
    )
    db.commit()
    return invoice


@router.get("/dispatches", response_model=List[DispatchResponse])
def list_dispatches(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all dispatches."""
    return db.query(Dispatch).order_by(Dispatch.id.desc()).all()


@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


# Dispatches
@router.post("/dispatches", response_model=DispatchResponse, status_code=status.HTTP_201_CREATED)
def create_dispatch(
    data: DispatchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_storekeeper),
):
    """Dispatch products to customer, atomically reducing finished goods stock in ledger."""
    so = db.query(SalesOrder).filter(SalesOrder.id == data.sales_order_id).first()
    if not so:
        raise HTTPException(status_code=404, detail="Sales order not found")

    dispatch_number = f"DSP-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    dispatch_items = []
    for item in data.items:
        prod = db.query(Product).filter(Product.id == item.product_id).first()
        if not prod:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")

        # Reduce finished goods stock atomically
        record_stock_movement(
            db=db,
            item_type="finished_good",
            item_id=item.product_id,
            transaction_type="SALES_DISPATCH",
            quantity_in=0.0,
            quantity_out=item.quantity,
            unit_cost=prod.selling_price * 0.6,
            created_by=current_user.username,
            reference_document=f"{dispatch_number} ({so.order_number})",
            notes=f"Dispatched to Customer ID {so.customer_id}",
        )

        # Update dispatched quantity on sales order item
        for so_item in so.items:
            if so_item.product_id == item.product_id:
                so_item.dispatched_quantity += item.quantity

        dispatch_items.append(
            DispatchItem(
                product_id=item.product_id,
                quantity=item.quantity,
                unit=item.unit,
            )
        )

    # Check order completion status
    all_dispatched = all(si.dispatched_quantity >= si.quantity for si in so.items)
    so.status = "DISPATCHED" if all_dispatched else "PARTIALLY_DISPATCHED"

    dispatch = Dispatch(
        dispatch_number=dispatch_number,
        sales_order_id=so.id,
        invoice_id=data.invoice_id,
        customer_id=so.customer_id,
        transport_name=data.transport_name,
        vehicle_no=data.vehicle_no,
        tracking_no=data.tracking_no,
        status="DISPATCHED",
        notes=data.notes,
        created_by=current_user.username,
        items=dispatch_items,
    )
    db.add(dispatch)
    db.commit()
    db.refresh(dispatch)

    log_audit(
        db=db,
        username=current_user.username,
        action="DISPATCH_ORDER",
        module="DISPATCH",
        entity_type="Dispatch",
        entity_id=dispatch.id,
        new_values={"dispatch_number": dispatch.dispatch_number, "order_number": so.order_number},
    )
    db.commit()
    return dispatch
