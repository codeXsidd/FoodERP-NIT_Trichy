"""Sales Orders and Order Items schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class SalesOrderItemBase(BaseModel):
    product_id: int
    quantity: float = Field(..., gt=0)
    unit_price: float = Field(..., ge=0)
    discount_pct: float = Field(default=0.0, ge=0, le=100)
    tax_rate: float = 12.0


class SalesOrderItemCreate(SalesOrderItemBase):
    pass


class SalesOrderItemResponse(SalesOrderItemBase):
    id: int
    order_id: int
    dispatched_quantity: float
    tax_amount: float
    total_amount: float

    class Config:
        from_attributes = True


class SalesOrderCreate(BaseModel):
    customer_id: int
    required_date: Optional[datetime] = None
    delivery_address: str
    notes: Optional[str] = None
    items: List[SalesOrderItemCreate]


class SalesOrderResponse(BaseModel):
    id: int
    order_number: str
    customer_id: int
    salesman_id: int
    order_date: datetime
    required_date: Optional[datetime] = None
    delivery_address: str
    status: str
    subtotal: float
    discount_amount: float
    tax_amount: float
    total_amount: float
    notes: Optional[str] = None
    created_by: str
    approved_by: Optional[str] = None
    created_at: datetime
    items: List[SalesOrderItemResponse] = []

    class Config:
        from_attributes = True
