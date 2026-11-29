"""Transaction-based Inventory Service with Ledger Recording."""

from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.inventory import InventoryLedger
from app.models.master import Product, RawMaterial, PackagingMaterial
from app.services.audit_service import log_audit


def record_stock_movement(
    db: Session,
    item_type: str,  # "raw_material" | "packaging" | "finished_good"
    item_id: int,
    transaction_type: str,
    quantity_in: float,
    quantity_out: float,
    unit_cost: float,
    created_by: str,
    reference_document: Optional[str] = None,
    notes: Optional[str] = None,
) -> InventoryLedger:
    """Record an immutable inventory ledger transaction and update master item balance atomically."""
    if quantity_in < 0 or quantity_out < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Stock movement quantities cannot be negative.",
        )

    item_code = ""
    item_name = ""
    unit = ""
    current_balance = 0.0

    if item_type == "raw_material":
        rm = db.query(RawMaterial).filter(RawMaterial.id == item_id).with_for_update().first()
        if not rm:
            raise HTTPException(status_code=404, detail=f"Raw material ID {item_id} not found")
        item_code = rm.code
        item_name = rm.name
        unit = rm.base_unit
        current_balance = rm.current_stock
        new_balance = current_balance + quantity_in - quantity_out
        if new_balance < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient raw material stock for '{rm.name}'. Current: {current_balance}, Requested: {quantity_out}",
            )
        # Revalue receipts using the moving weighted-average method. Opening
        # balances retain the configured opening rate; only GRN purchase receipts
        # change the weighted average cost.
        if transaction_type == "PURCHASE_RECEIPT" and quantity_in > 0:
            prior_value = current_balance * rm.average_cost
            received_value = quantity_in * unit_cost
            rm.average_cost = round((prior_value + received_value) / new_balance, 4) if new_balance > 0 else rm.average_cost
        rm.current_stock = new_balance

    elif item_type == "packaging":
        pm = db.query(PackagingMaterial).filter(PackagingMaterial.id == item_id).with_for_update().first()
        if not pm:
            raise HTTPException(status_code=404, detail=f"Packaging material ID {item_id} not found")
        item_code = pm.code
        item_name = pm.name
        unit = pm.unit
        current_balance = pm.current_stock
        new_balance = current_balance + quantity_in - quantity_out
        if new_balance < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient packaging stock for '{pm.name}'. Current: {current_balance}, Requested: {quantity_out}",
            )
        pm.current_stock = new_balance

    elif item_type == "finished_good":
        prod = db.query(Product).filter(Product.id == item_id).with_for_update().first()
        if not prod:
            raise HTTPException(status_code=404, detail=f"Product ID {item_id} not found")
        item_code = prod.code
        item_name = prod.name
        unit = prod.unit
        current_balance = prod.current_stock
        new_balance = current_balance + quantity_in - quantity_out
        if new_balance < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient finished goods stock for '{prod.name}'. Current: {current_balance}, Requested: {quantity_out}",
            )
        prod.current_stock = new_balance

    else:
        raise HTTPException(status_code=400, detail=f"Invalid item_type '{item_type}'")

    net_qty = quantity_in if quantity_in > 0 else quantity_out
    total_value = round(net_qty * unit_cost, 2)

    ledger_entry = InventoryLedger(
        item_type=item_type,
        item_id=item_id,
        item_code=item_code,
        item_name=item_name,
        transaction_type=transaction_type,
        reference_document=reference_document,
        quantity_in=quantity_in,
        quantity_out=quantity_out,
        balance_after=new_balance,
        unit=unit,
        unit_cost=unit_cost,
        total_value=total_value,
        created_by=created_by,
        notes=notes,
    )
    db.add(ledger_entry)
    db.flush()

    log_audit(
        db=db,
        username=created_by,
        action="STOCK_MOVEMENT",
        module="INVENTORY",
        entity_type=item_type,
        entity_id=item_id,
        new_values={
            "transaction_type": transaction_type,
            "quantity_in": quantity_in,
            "quantity_out": quantity_out,
            "balance_after": new_balance,
            "reference": reference_document,
        },
        notes=notes,
    )

    return ledger_entry
