"""Inventory and Stock Ledger schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class StockAdjustmentCreate(BaseModel):
    item_type: str = Field(..., description="raw_material | packaging | finished_good")
    item_id: int
    adjustment_type: str = Field(..., description="ADD | DEDUCT")
    quantity: float = Field(..., gt=0)
    reason: str = Field(..., min_length=3)


class InventoryLedgerResponse(BaseModel):
    id: int
    transaction_date: datetime
    item_type: str
    item_id: int
    item_code: str
    item_name: str
    transaction_type: str
    reference_document: Optional[str] = None
    quantity_in: float
    quantity_out: float
    balance_after: float
    unit: str
    unit_cost: float
    total_value: float
    created_by: str
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class StockValuationSummary(BaseModel):
    raw_materials_value: float
    packaging_materials_value: float
    finished_goods_value: float
    total_inventory_value: float
    low_stock_count: int
