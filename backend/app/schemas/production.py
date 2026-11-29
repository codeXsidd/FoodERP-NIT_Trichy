"""Production Planning, Consumption, and Output schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class ProductionOrderCreate(BaseModel):
    product_id: int
    bom_id: int
    planned_quantity: float = Field(..., gt=0)
    due_date: Optional[datetime] = None
    notes: Optional[str] = None


class MaterialConsumptionInput(BaseModel):
    item_type: str
    item_id: int
    actual_consumed_qty: float = Field(..., ge=0)


class ProductionCompleteRequest(BaseModel):
    actual_output_qty: float = Field(..., gt=0)
    rejected_qty: float = Field(default=0.0, ge=0)
    wastage_qty: float = Field(default=0.0, ge=0)
    batch_number: Optional[str] = None
    direct_labour_cost: float = Field(default=0.0, ge=0)
    allocated_overhead_cost: float = Field(default=0.0, ge=0)
    consumptions: List[MaterialConsumptionInput]


class ProductionConsumptionResponse(BaseModel):
    id: int
    item_type: str
    item_id: int
    item_name: str
    planned_qty: float
    actual_consumed_qty: float
    unit: str
    unit_cost: float
    total_cost: float

    class Config:
        from_attributes = True


class ProductionOutputResponse(BaseModel):
    id: int
    product_id: int
    batch_number: str
    quantity_produced: float
    quantity_rejected: float
    quantity_wastage: float
    unit_cost: float
    created_at: datetime

    class Config:
        from_attributes = True


class ProductionOrderResponse(BaseModel):
    id: int
    order_number: str
    product_id: int
    bom_id: int
    planned_quantity: float
    start_date: datetime
    due_date: Optional[datetime] = None
    status: str
    actual_output_qty: float
    rejected_qty: float
    wastage_qty: float
    notes: Optional[str] = None
    created_by: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    consumptions: List[ProductionConsumptionResponse] = []
    outputs: List[ProductionOutputResponse] = []

    class Config:
        from_attributes = True
