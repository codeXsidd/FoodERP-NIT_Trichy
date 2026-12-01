"""Payments, Expenses, and Costing schemas."""

from datetime import datetime
from typing import Dict, Optional
from pydantic import BaseModel, Field


class PaymentCreate(BaseModel):
    payment_type: str = Field(..., description="CUSTOMER_RECEIPT | SUPPLIER_PAYMENT")
    entity_id: int
    invoice_id: Optional[int] = None
    po_id: Optional[int] = None
    amount: float = Field(..., gt=0)
    payment_mode: str = "BANK_TRANSFER"
    reference_no: Optional[str] = None
    notes: Optional[str] = None


class PaymentResponse(BaseModel):
    id: int
    payment_number: str
    payment_type: str
    entity_id: int
    entity_name: str
    invoice_id: Optional[int] = None
    po_id: Optional[int] = None
    payment_date: datetime
    amount: float
    payment_mode: str
    reference_no: Optional[str] = None
    notes: Optional[str] = None
    created_by: str
    created_at: datetime

    class Config:
        from_attributes = True


class ExpenseCreate(BaseModel):
    category: str
    description: str
    amount: float = Field(..., gt=0)
    expense_date: Optional[datetime] = None
    payment_mode: str = "BANK_TRANSFER"
    reference_no: Optional[str] = None


class ExpenseResponse(BaseModel):
    id: int
    expense_number: str
    category: str
    description: str
    amount: float
    expense_date: datetime
    payment_mode: str
    reference_no: Optional[str] = None
    created_by: str
    created_at: datetime

    class Config:
        from_attributes = True


class ProductionCostingResponse(BaseModel):
    id: int
    production_order_id: int
    product_id: int
    batch_no: str
    units_produced: float
    raw_material_cost: float
    packaging_cost: float
    direct_labour_cost: float
    allocated_overhead_cost: float
    total_production_cost: float
    cost_per_unit: float
    standard_cost_per_unit: float
    cost_variance: float
    material_variance: float
    wastage_variance: float
    yield_variance_pct: float
    consumption_variances: Dict[str, Dict[str, Optional[float]]]
    created_at: datetime

    class Config:
        from_attributes = True
