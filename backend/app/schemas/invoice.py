"""GST Invoicing and Dispatch schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class InvoiceItemResponse(BaseModel):
    id: int
    product_id: int
    item_name: str
    hsn_code: str
    quantity: float
    unit_price: float
    discount_amount: float
    taxable_value: float
    gst_rate: float
    cgst_amount: float
    sgst_amount: float
    igst_amount: float
    total_amount: float

    class Config:
        from_attributes = True


class InvoiceCreateFromOrder(BaseModel):
    sales_order_id: int
    due_date: Optional[datetime] = None
    notes: Optional[str] = None


class InvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    sales_order_id: Optional[int] = None
    customer_id: int
    invoice_date: datetime
    due_date: Optional[datetime] = None
    status: str
    customer_gstin: Optional[str] = None
    place_of_supply: str
    is_interstate: bool
    taxable_amount: float
    cgst_amount: float
    sgst_amount: float
    igst_amount: float
    total_amount: float
    amount_in_words: Optional[str] = None
    paid_amount: float
    outstanding_amount: float
    notes: Optional[str] = None
    created_by: str
    created_at: datetime
    items: List[InvoiceItemResponse] = []

    class Config:
        from_attributes = True


class DispatchItemCreate(BaseModel):
    product_id: int
    quantity: float = Field(..., gt=0)
    unit: str = "Packet"


class DispatchCreate(BaseModel):
    sales_order_id: int
    invoice_id: Optional[int] = None
    transport_name: Optional[str] = None
    vehicle_no: Optional[str] = None
    tracking_no: Optional[str] = None
    notes: Optional[str] = None
    items: List[DispatchItemCreate]


class DispatchItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: float
    unit: str

    class Config:
        from_attributes = True


class DispatchResponse(BaseModel):
    id: int
    dispatch_number: str
    sales_order_id: int
    invoice_id: Optional[int] = None
    customer_id: int
    dispatch_date: datetime
    transport_name: Optional[str] = None
    vehicle_no: Optional[str] = None
    tracking_no: Optional[str] = None
    status: str
    notes: Optional[str] = None
    created_by: str
    created_at: datetime
    items: List[DispatchItemResponse] = []

    class Config:
        from_attributes = True
