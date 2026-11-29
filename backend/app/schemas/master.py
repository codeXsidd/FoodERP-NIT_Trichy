"""Master Data schemas for Customers, Suppliers, Products, Materials, Units."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# Customer
class CustomerBase(BaseModel):
    code: str = Field(..., max_length=20)
    name: str = Field(..., max_length=100)
    contact_person: Optional[str] = None
    phone: str = Field(..., max_length=20)
    email: Optional[str] = None
    billing_address: str
    shipping_address: Optional[str] = None
    gstin: Optional[str] = None
    state: str = "Tamil Nadu"
    credit_limit: float = 0.0
    opening_balance: float = 0.0
    status: str = "ACTIVE"


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    billing_address: Optional[str] = None
    shipping_address: Optional[str] = None
    gstin: Optional[str] = None
    state: Optional[str] = None
    credit_limit: Optional[float] = None
    status: Optional[str] = None


class CustomerResponse(CustomerBase):
    id: int
    current_balance: float
    created_at: datetime

    class Config:
        from_attributes = True


# Supplier
class SupplierBase(BaseModel):
    code: str = Field(..., max_length=20)
    name: str = Field(..., max_length=100)
    contact_person: Optional[str] = None
    phone: str = Field(..., max_length=20)
    email: Optional[str] = None
    address: str
    gstin: Optional[str] = None
    payment_terms: str = "Net 30"
    opening_balance: float = 0.0
    status: str = "ACTIVE"


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    name: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    gstin: Optional[str] = None
    payment_terms: Optional[str] = None
    status: Optional[str] = None


class SupplierResponse(SupplierBase):
    id: int
    current_balance: float
    created_at: datetime

    class Config:
        from_attributes = True


# Product Category
class ProductCategoryBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None


class ProductCategoryCreate(ProductCategoryBase):
    pass


class ProductCategoryResponse(ProductCategoryBase):
    id: int

    class Config:
        from_attributes = True


# Product
class ProductBase(BaseModel):
    code: str
    name: str
    category_id: Optional[int] = None
    description: Optional[str] = None
    sku: Optional[str] = None
    unit: str = "Packet"
    selling_price: float
    hsn_code: str = "21069099"
    gst_rate: float = 12.0
    min_stock: float = 50.0
    status: str = "ACTIVE"


class ProductCreate(ProductBase):
    opening_stock: float = 0.0


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category_id: Optional[int] = None
    description: Optional[str] = None
    selling_price: Optional[float] = None
    hsn_code: Optional[str] = None
    gst_rate: Optional[float] = None
    min_stock: Optional[float] = None
    status: Optional[str] = None


class ProductResponse(ProductBase):
    id: int
    current_stock: float
    created_at: datetime

    class Config:
        from_attributes = True


# Raw Material
class RawMaterialBase(BaseModel):
    code: str
    name: str
    category: str = "Flour"
    purchase_unit: str = "Kg"
    base_unit: str = "Kg"
    unit_conversion_ratio: float = 1.0
    average_cost: float
    min_stock: float = 20.0
    supplier_id: Optional[int] = None
    status: str = "ACTIVE"


class RawMaterialCreate(RawMaterialBase):
    opening_stock: float = 0.0


class RawMaterialUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    purchase_unit: Optional[str] = None
    average_cost: Optional[float] = None
    min_stock: Optional[float] = None
    supplier_id: Optional[int] = None
    status: Optional[str] = None


class RawMaterialResponse(RawMaterialBase):
    id: int
    current_stock: float
    created_at: datetime

    class Config:
        from_attributes = True


# Packaging Material
class PackagingMaterialBase(BaseModel):
    code: str
    name: str
    unit: str = "Piece"
    purchase_cost: float
    min_stock: float = 100.0
    status: str = "ACTIVE"


class PackagingMaterialCreate(PackagingMaterialBase):
    opening_stock: float = 0.0


class PackagingMaterialUpdate(BaseModel):
    name: Optional[str] = None
    unit: Optional[str] = None
    purchase_cost: Optional[float] = None
    min_stock: Optional[float] = None
    status: Optional[str] = None


class PackagingMaterialResponse(PackagingMaterialBase):
    id: int
    current_stock: float
    created_at: datetime

    class Config:
        from_attributes = True


# Units
class UnitBase(BaseModel):
    code: str
    name: str
    symbol: str
    base_unit: Optional[str] = None
    conversion_factor: float = 1.0


class UnitCreate(UnitBase):
    pass


class UnitResponse(UnitBase):
    id: int

    class Config:
        from_attributes = True
