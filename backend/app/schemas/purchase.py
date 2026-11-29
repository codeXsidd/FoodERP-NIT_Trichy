"""Purchase Order and Goods Receipt schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class PurchaseItemBase(BaseModel):
    item_type: str  # raw_material | packaging
    raw_material_id: Optional[int] = None
    packaging_material_id: Optional[int] = None
    item_name: str
    quantity: float = Field(..., gt=0)
    unit: str
    unit_price: float = Field(..., ge=0)
    tax_rate: float = 5.0


class PurchaseItemCreate(PurchaseItemBase):
    pass


class PurchaseItemResponse(PurchaseItemBase):
    id: int
    po_id: int
    received_quantity: float
    tax_amount: float
    total_amount: float

    class Config:
        from_attributes = True


class PurchaseOrderCreate(BaseModel):
    supplier_id: int
    expected_date: Optional[datetime] = None
    notes: Optional[str] = None
    items: List[PurchaseItemCreate]


class PurchaseOrderResponse(BaseModel):
    id: int
    po_number: str
    supplier_id: int
    order_date: datetime
    expected_date: Optional[datetime] = None
    status: str
    subtotal: float
    tax_amount: float
    total_amount: float
    notes: Optional[str] = None
    created_by: str
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    created_at: datetime
    items: List[PurchaseItemResponse] = []

    class Config:
        from_attributes = True


class GoodsReceiptItemCreate(BaseModel):
    po_item_id: int
    received_qty: float = Field(..., ge=0)
    accepted_qty: float = Field(..., ge=0)
    rejected_qty: float = Field(default=0.0, ge=0)
    rejection_reason: Optional[str] = None


class GoodsReceiptCreate(BaseModel):
    po_id: int
    supplier_invoice_no: Optional[str] = None
    vehicle_no: Optional[str] = None
    notes: Optional[str] = None
    items: List[GoodsReceiptItemCreate]


class GoodsReceiptItemResponse(BaseModel):
    id: int
    item_name: str
    received_qty: float
    accepted_qty: float
    rejected_qty: float
    unit: str
    unit_price: float
    rejection_reason: Optional[str] = None

    class Config:
        from_attributes = True


class GoodsReceiptResponse(BaseModel):
    id: int
    grn_number: str
    po_id: int
    supplier_id: int
    receipt_date: datetime
    supplier_invoice_no: Optional[str] = None
    vehicle_no: Optional[str] = None
    status: str
    total_accepted_value: float
    notes: Optional[str] = None
    created_by: str
    created_at: datetime
    items: List[GoodsReceiptItemResponse] = []

    class Config:
        from_attributes = True
