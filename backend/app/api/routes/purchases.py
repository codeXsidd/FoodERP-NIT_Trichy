"""Purchase Order and Goods Receipt API routes."""

import uuid
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_admin, require_storekeeper
from app.db.session import get_db
from app.models.master import PackagingMaterial, RawMaterial, Supplier
from app.models.purchase import GoodsReceipt, GoodsReceiptItem, PurchaseItem, PurchaseOrder
from app.models.user import User
from app.schemas.purchase import (
    GoodsReceiptCreate,
    GoodsReceiptResponse,
    PurchaseOrderCreate,
    PurchaseOrderResponse,
)
from app.services.audit_service import log_audit
from app.services.inventory_service import record_stock_movement

router = APIRouter(prefix="/purchases", tags=["Purchases"])


@router.get("", response_model=List[PurchaseOrderResponse])
def list_purchase_orders(
    supplier_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(PurchaseOrder)
    if supplier_id:
        query = query.filter(PurchaseOrder.supplier_id == supplier_id)
    if status_filter:
        query = query.filter(PurchaseOrder.status == status_filter)
    return query.order_by(PurchaseOrder.id.desc()).all()


@router.post("", response_model=PurchaseOrderResponse, status_code=status.HTTP_201_CREATED)
def create_purchase_order(
    data: PurchaseOrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_storekeeper),
):
    supplier = db.query(Supplier).filter(Supplier.id == data.supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    po_number = f"PO-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    subtotal = 0.0
    tax_total = 0.0
    items = []
    for item in data.items:
        line_sub = round(item.quantity * item.unit_price, 2)
        line_tax = round(line_sub * (item.tax_rate / 100), 2)
        subtotal += line_sub
        tax_total += line_tax

        items.append(
            PurchaseItem(
                item_type=item.item_type,
                raw_material_id=item.raw_material_id,
                packaging_material_id=item.packaging_material_id,
                item_name=item.item_name,
                quantity=item.quantity,
                received_quantity=0.0,
                unit=item.unit,
                unit_price=item.unit_price,
                tax_rate=item.tax_rate,
                tax_amount=line_tax,
                total_amount=round(line_sub + line_tax, 2),
            )
        )

    po = PurchaseOrder(
        po_number=po_number,
        supplier_id=data.supplier_id,
        expected_date=data.expected_date,
        status="DRAFT",
        subtotal=round(subtotal, 2),
        tax_amount=round(tax_total, 2),
        total_amount=round(subtotal + tax_total, 2),
        notes=data.notes,
        created_by=current_user.username,
        items=items,
    )
    db.add(po)
    db.commit()
    db.refresh(po)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_PO",
        module="PURCHASE",
        entity_type="PurchaseOrder",
        entity_id=po.id,
        new_values={"po_number": po.po_number, "total_amount": po.total_amount},
    )
    db.commit()
    return po


@router.post("/{po_id}/approve", response_model=PurchaseOrderResponse)
def approve_purchase_order(
    po_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    if not po:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    if po.status != "DRAFT":
        raise HTTPException(status_code=400, detail=f"Cannot approve PO with status '{po.status}'")

    po.status = "APPROVED"
    po.approved_by = current_user.username
    po.approved_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(po)

    log_audit(
        db=db,
        username=current_user.username,
        action="APPROVE_PO",
        module="PURCHASE",
        entity_type="PurchaseOrder",
        entity_id=po.id,
        notes=f"PO {po.po_number} approved",
    )
    db.commit()
    return po


@router.get("/grn", response_model=List[GoodsReceiptResponse])
def list_goods_receipts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all goods receipt notes (GRNs)."""
    return db.query(GoodsReceipt).order_by(GoodsReceipt.id.desc()).all()


@router.post("/grn", response_model=GoodsReceiptResponse, status_code=status.HTTP_201_CREATED)
def create_goods_receipt(
    data: GoodsReceiptCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_storekeeper),
):
    """Receive goods, post to inventory ledger, and update supplier balance atomically."""
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == data.po_id).first()
    if not po:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    if po.status != "APPROVED":
        raise HTTPException(status_code=400, detail="Goods can only be received for APPROVED purchase orders")

    grn_number = f"GRN-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    total_accepted_val = 0.0
    grn_items = []

    for item_data in data.items:
        po_item = db.query(PurchaseItem).filter(PurchaseItem.id == item_data.po_item_id).first()
        if not po_item:
            raise HTTPException(status_code=404, detail=f"PO item {item_data.po_item_id} not found")

        # Update received quantity on PO item
        po_item.received_quantity += item_data.received_qty

        # Record accepted stock movement into inventory ledger
        if item_data.accepted_qty > 0:
            target_id = po_item.raw_material_id if po_item.item_type == "raw_material" else po_item.packaging_material_id

            # Update weighted-average valuation BEFORE stock quantity is incremented
            if po_item.item_type == "raw_material" and target_id:
                rm = db.query(RawMaterial).filter(RawMaterial.id == target_id).with_for_update().first()
                if rm and (rm.current_stock + item_data.accepted_qty) > 0:
                    total_val = (rm.current_stock * rm.average_cost) + (item_data.accepted_qty * po_item.unit_price)
                    rm.average_cost = round(total_val / (rm.current_stock + item_data.accepted_qty), 4)
            elif po_item.item_type == "packaging" and target_id:
                pm = db.query(PackagingMaterial).filter(PackagingMaterial.id == target_id).with_for_update().first()
                if pm and (pm.current_stock + item_data.accepted_qty) > 0:
                    total_val = (pm.current_stock * pm.purchase_cost) + (item_data.accepted_qty * po_item.unit_price)
                    pm.purchase_cost = round(total_val / (pm.current_stock + item_data.accepted_qty), 4)

            record_stock_movement(
                db=db,
                item_type=po_item.item_type,
                item_id=target_id,
                transaction_type="PURCHASE_RECEIPT",
                quantity_in=item_data.accepted_qty,
                quantity_out=0.0,
                unit_cost=po_item.unit_price,
                created_by=current_user.username,
                reference_document=f"{grn_number} ({po.po_number})",
                notes=f"GRN receipt from Supplier ID {po.supplier_id}",
            )
            accepted_val = round(item_data.accepted_qty * po_item.unit_price, 2)
            total_accepted_val += accepted_val

        grn_items.append(
            GoodsReceiptItem(
                po_item_id=po_item.id,
                item_type=po_item.item_type,
                item_id=po_item.raw_material_id or po_item.packaging_material_id or 0,
                item_name=po_item.item_name,
                received_qty=item_data.received_qty,
                accepted_qty=item_data.accepted_qty,
                rejected_qty=item_data.rejected_qty,
                unit=po_item.unit,
                unit_price=po_item.unit_price,
                rejection_reason=item_data.rejection_reason,
            )
        )

    # Check if PO is completely received
    all_received = all(i.received_quantity >= i.quantity for i in po.items)
    if all_received:
        po.status = "RECEIVED"

    # Update supplier current balance (amount owed to supplier)
    supplier = db.query(Supplier).filter(Supplier.id == po.supplier_id).first()
    if supplier:
        supplier.current_balance = round(supplier.current_balance + total_accepted_val, 2)

    grn = GoodsReceipt(
        grn_number=grn_number,
        po_id=po.id,
        supplier_id=po.supplier_id,
        supplier_invoice_no=data.supplier_invoice_no,
        vehicle_no=data.vehicle_no,
        status="RECEIVED",
        total_accepted_value=round(total_accepted_val, 2),
        notes=data.notes,
        created_by=current_user.username,
        items=grn_items,
    )
    db.add(grn)
    db.commit()
    db.refresh(grn)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_GRN",
        module="PURCHASE",
        entity_type="GoodsReceipt",
        entity_id=grn.id,
        new_values={"grn_number": grn.grn_number, "total_value": total_accepted_val},
    )
    db.commit()
    return grn
