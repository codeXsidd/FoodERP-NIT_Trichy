"""Production Planning, Issue, Execution, Output, and Costing routes."""

import json
import uuid
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_production
from app.db.session import get_db
from app.models.bom import BOM
from app.models.finance import ProductionCosting
from app.models.master import Product, RawMaterial, PackagingMaterial
from app.models.production import (
    ProductionConsumption,
    ProductionOrder,
    ProductionOutput,
)
from app.models.user import User
from app.schemas.production import (
    ProductionCompleteRequest,
    ProductionOrderCreate,
    ProductionOrderResponse,
)
from app.services.audit_service import log_audit
from app.services.inventory_service import record_stock_movement

router = APIRouter(prefix="/productions", tags=["Production"])


@router.get("", response_model=List[ProductionOrderResponse])
def list_production_orders(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(ProductionOrder)
    if status_filter:
        query = query.filter(ProductionOrder.status == status_filter)
    return query.order_by(ProductionOrder.id.desc()).all()


@router.post("", response_model=ProductionOrderResponse, status_code=status.HTTP_201_CREATED)
def create_production_order(
    data: ProductionOrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_production),
):
    product = db.query(Product).filter(Product.id == data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    bom = db.query(BOM).filter(BOM.id == data.bom_id).first()
    if not bom or not bom.is_active:
        raise HTTPException(status_code=400, detail="Active BOM is required for production")

    order_num = f"PRD-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    # Pre-populate planned consumption from BOM requirements
    scale_factor = data.planned_quantity / max(bom.expected_yield, 1.0)
    consumptions = []
    for bi in bom.items:
        planned_qty = round(bi.quantity * scale_factor, 2)
        item_id = bi.raw_material_id if bi.item_type == "raw_material" else bi.packaging_material_id
        item_name = bi.raw_material.name if bi.item_type == "raw_material" and bi.raw_material else (
            bi.packaging_material.name if bi.packaging_material else "Item"
        )
        consumptions.append(
            ProductionConsumption(
                item_type=bi.item_type,
                item_id=item_id,
                item_name=item_name,
                planned_qty=planned_qty,
                actual_consumed_qty=0.0,
                unit=bi.unit,
                unit_cost=bi.standard_cost / max(bi.quantity, 1.0),
                total_cost=0.0,
            )
        )

    order = ProductionOrder(
        order_number=order_num,
        product_id=data.product_id,
        bom_id=data.bom_id,
        planned_quantity=data.planned_quantity,
        due_date=data.due_date,
        status="PLANNED",
        created_by=current_user.username,
        notes=data.notes,
        consumptions=consumptions,
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_PRODUCTION_ORDER",
        module="PRODUCTION",
        entity_type="ProductionOrder",
        entity_id=order.id,
        new_values={"order_number": order.order_number, "planned_qty": order.planned_quantity},
    )
    db.commit()
    return order


@router.post("/{order_id}/start", response_model=ProductionOrderResponse)
def start_production(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_production),
):
    order = db.query(ProductionOrder).filter(ProductionOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Production order not found")
    if order.status not in ["PLANNED", "ISSUED"]:
        raise HTTPException(status_code=400, detail=f"Cannot start order with status '{order.status}'")

    order.status = "IN_PROGRESS"
    db.commit()
    db.refresh(order)
    return order


@router.post("/{order_id}/complete", response_model=ProductionOrderResponse)
def complete_production(
    order_id: int,
    data: ProductionCompleteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_production),
):
    """Complete production run: consume raw materials, increase finished goods stock, record cost & variance."""
    order = db.query(ProductionOrder).filter(ProductionOrder.id == order_id).with_for_update().first()
    if not order:
        raise HTTPException(status_code=404, detail="Production order not found")
    if order.status == "COMPLETED":
        raise HTTPException(status_code=400, detail="Production order has already been completed.")
    if order.status not in ["PLANNED", "ISSUED", "IN_PROGRESS"]:
        raise HTTPException(status_code=400, detail=f"Cannot complete order with status '{order.status}'")

    batch_no = data.batch_number or f"BATCH-{datetime.now().strftime('%Y%m%d')}-{order.id}"

    # 1. Deduct raw material and packaging stock according to actual consumption
    total_rm_cost = 0.0
    total_pm_cost = 0.0

    consumption_dict = {f"{c.item_type}_{c.item_id}": c.actual_consumed_qty for c in data.consumptions}

    for pc in order.consumptions:
        key = f"{pc.item_type}_{pc.item_id}"
        actual_qty = consumption_dict.get(key, pc.planned_qty)
        pc.actual_consumed_qty = actual_qty

        # Lookup current item cost
        unit_cost = 0.0
        if pc.item_type == "raw_material":
            rm = db.query(RawMaterial).filter(RawMaterial.id == pc.item_id).first()
            unit_cost = rm.average_cost if rm else pc.unit_cost
        elif pc.item_type == "packaging":
            pm = db.query(PackagingMaterial).filter(PackagingMaterial.id == pc.item_id).first()
            unit_cost = pm.purchase_cost if pm else pc.unit_cost

        pc.unit_cost = unit_cost
        line_cost = round(actual_qty * unit_cost, 2)
        pc.total_cost = line_cost

        if pc.item_type == "raw_material":
            total_rm_cost += line_cost
        else:
            total_pm_cost += line_cost

        # Execute immutable stock reduction in ledger
        if actual_qty > 0:
            record_stock_movement(
                db=db,
                item_type=pc.item_type,
                item_id=pc.item_id,
                transaction_type="MATERIAL_ISSUE",
                quantity_in=0.0,
                quantity_out=actual_qty,
                unit_cost=unit_cost,
                created_by=current_user.username,
                reference_document=f"{order.order_number} ({batch_no})",
                notes=f"Production consumption for {order.product.name}",
            )

    # 2. Increase finished goods stock
    direct_labour = data.direct_labour_cost
    overhead = data.allocated_overhead_cost
    total_production_cost = round(total_rm_cost + total_pm_cost + direct_labour + overhead, 2)
    actual_unit_cost = round(total_production_cost / max(data.actual_output_qty, 1.0), 2)

    record_stock_movement(
        db=db,
        item_type="finished_good",
        item_id=order.product_id,
        transaction_type="PRODUCTION_OUTPUT",
        quantity_in=data.actual_output_qty,
        quantity_out=0.0,
        unit_cost=actual_unit_cost,
        created_by=current_user.username,
        reference_document=f"{order.order_number} ({batch_no})",
        notes=f"Completed production run batch {batch_no}",
    )

    # Record output entity
    output_entry = ProductionOutput(
        production_order_id=order.id,
        product_id=order.product_id,
        batch_number=batch_no,
        quantity_produced=data.actual_output_qty,
        quantity_rejected=data.rejected_qty,
        quantity_wastage=data.wastage_qty,
        unit_cost=actual_unit_cost,
    )
    db.add(output_entry)

    # 3. Calculate yield and per-material consumption variances against the BOM.
    yield_variance_pct = round(
        ((data.actual_output_qty - order.planned_quantity) / order.planned_quantity) * 100.0,
        2,
    ) if order.planned_quantity > 0 else 0.0
    consumption_variances = {}
    for pc in order.consumptions:
        variance_pct = (
            round(((pc.actual_consumed_qty - pc.planned_qty) / pc.planned_qty) * 100.0, 2)
            if pc.planned_qty > 0 else None
        )
        key = f"{pc.item_type}:{pc.item_name}"
        consumption_variances[key] = {
            "planned_quantity": pc.planned_qty,
            "actual_quantity": pc.actual_consumed_qty,
            "variance_pct": variance_pct,
        }

    # 4. Calculate Cost Variance against BOM Standard Cost
    std_unit_cost = order.bom.standard_cost if order.bom else actual_unit_cost
    cost_variance = round(actual_unit_cost - std_unit_cost, 2)

    costing = ProductionCosting(
        production_order_id=order.id,
        product_id=order.product_id,
        batch_no=batch_no,
        units_produced=data.actual_output_qty,
        raw_material_cost=round(total_rm_cost, 2),
        packaging_cost=round(total_pm_cost, 2),
        direct_labour_cost=round(direct_labour, 2),
        allocated_overhead_cost=round(overhead, 2),
        total_production_cost=total_production_cost,
        cost_per_unit=actual_unit_cost,
        standard_cost_per_unit=std_unit_cost,
        cost_variance=cost_variance,
        material_variance=round(total_rm_cost - (order.planned_quantity * std_unit_cost * 0.7), 2),
        wastage_variance=round(data.wastage_qty - (order.planned_quantity * 0.02), 2),
        yield_variance_pct=yield_variance_pct,
        consumption_variances=consumption_variances,
    )
    db.add(costing)

    # 5. Mark order as completed
    order.status = "COMPLETED"
    order.actual_output_qty = data.actual_output_qty
    order.rejected_qty = data.rejected_qty
    order.wastage_qty = data.wastage_qty
    order.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(order)

    log_audit(
        db=db,
        username=current_user.username,
        action="COMPLETE_PRODUCTION",
        module="PRODUCTION",
        entity_type="ProductionOrder",
        entity_id=order.id,
        new_values={
            "output_qty": data.actual_output_qty,
            "unit_cost": actual_unit_cost,
            "total_cost": total_production_cost,
            "batch_no": batch_no,
        },
    )
    db.commit()
    return order
