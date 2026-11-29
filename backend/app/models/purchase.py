"""Purchase Order and Goods Receipt models."""

from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.db.base import Base


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, index=True)
    po_number = Column(String(50), unique=True, index=True, nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    order_date = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    expected_date = Column(DateTime, nullable=True)
    status = Column(String(30), default="DRAFT", nullable=False)
    # DRAFT, PENDING_APPROVAL, APPROVED, RECEIVED, CANCELLED
    subtotal = Column(Float, default=0.0, nullable=False)
    tax_amount = Column(Float, default=0.0, nullable=False)
    total_amount = Column(Float, default=0.0, nullable=False)
    notes = Column(Text, nullable=True)
    created_by = Column(String(50), nullable=False)
    approved_by = Column(String(50), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    supplier = relationship("Supplier")
    items = relationship("PurchaseItem", back_populates="purchase_order", cascade="all, delete-orphan")


class PurchaseItem(Base):
    __tablename__ = "purchase_items"

    id = Column(Integer, primary_key=True, index=True)
    po_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=False)
    item_type = Column(String(20), nullable=False)  # "raw_material" | "packaging"
    raw_material_id = Column(Integer, ForeignKey("raw_materials.id"), nullable=True)
    packaging_material_id = Column(Integer, ForeignKey("packaging_materials.id"), nullable=True)
    item_name = Column(String(100), nullable=False)
    quantity = Column(Float, nullable=False)
    received_quantity = Column(Float, default=0.0, nullable=False)
    unit = Column(String(20), nullable=False)
    unit_price = Column(Float, nullable=False)
    tax_rate = Column(Float, default=5.0, nullable=False)
    tax_amount = Column(Float, default=0.0, nullable=False)
    total_amount = Column(Float, default=0.0, nullable=False)

    purchase_order = relationship("PurchaseOrder", back_populates="items")


class GoodsReceipt(Base):
    __tablename__ = "goods_receipts"

    id = Column(Integer, primary_key=True, index=True)
    grn_number = Column(String(50), unique=True, index=True, nullable=False)
    po_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    receipt_date = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    supplier_invoice_no = Column(String(50), nullable=True)
    vehicle_no = Column(String(50), nullable=True)
    status = Column(String(20), default="RECEIVED", nullable=False)  # RECEIVED, INSPECTED, RETURNED
    total_accepted_value = Column(Float, default=0.0, nullable=False)
    notes = Column(Text, nullable=True)
    created_by = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    purchase_order = relationship("PurchaseOrder")
    supplier = relationship("Supplier")
    items = relationship("GoodsReceiptItem", back_populates="goods_receipt", cascade="all, delete-orphan")


class GoodsReceiptItem(Base):
    __tablename__ = "goods_receipt_items"

    id = Column(Integer, primary_key=True, index=True)
    grn_id = Column(Integer, ForeignKey("goods_receipts.id"), nullable=False)
    po_item_id = Column(Integer, ForeignKey("purchase_items.id"), nullable=True)
    item_type = Column(String(20), nullable=False)
    item_id = Column(Integer, nullable=False)
    item_name = Column(String(100), nullable=False)
    received_qty = Column(Float, nullable=False)
    accepted_qty = Column(Float, nullable=False)
    rejected_qty = Column(Float, default=0.0, nullable=False)
    unit = Column(String(20), nullable=False)
    unit_price = Column(Float, nullable=False)
    rejection_reason = Column(String(255), nullable=True)

    goods_receipt = relationship("GoodsReceipt", back_populates="items")
