"""Bill of Materials (BOM) schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class BOMItemBase(BaseModel):
    item_type: str = Field(..., description="raw_material | packaging")
    raw_material_id: Optional[int] = None
    packaging_material_id: Optional[int] = None
    quantity: float = Field(..., gt=0)
    unit: str
    standard_cost: float = 0.0


class BOMItemCreate(BOMItemBase):
    pass


class BOMItemResponse(BOMItemBase):
    id: int
    bom_id: int

    class Config:
        from_attributes = True


class BOMBase(BaseModel):
    product_id: int
    version: str = "v1.0"
    expected_yield: float = 1.0
    standard_wastage_pct: float = 2.0
    is_active: bool = True
    notes: Optional[str] = None


class BOMCreate(BOMBase):
    items: List[BOMItemCreate]


class BOMResponse(BOMBase):
    id: int
    standard_cost: float
    effective_date: datetime
    created_at: datetime
    items: List[BOMItemResponse] = []

    class Config:
        from_attributes = True
