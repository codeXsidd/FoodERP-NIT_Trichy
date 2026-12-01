"""Payments, Expenses, and Production Costing models."""

from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship
from app.db.base import Base


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    payment_number = Column(String(50), unique=True, index=True, nullable=False)
    payment_type = Column(String(30), nullable=False)  # "CUSTOMER_RECEIPT" | "SUPPLIER_PAYMENT"
    entity_id = Column(Integer, nullable=False)  # Customer ID or Supplier ID
    entity_name = Column(String(100), nullable=False)
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=True)
    po_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=True)
    payment_date = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    amount = Column(Float, nullable=False)
    payment_mode = Column(String(30), default="BANK_TRANSFER", nullable=False)  # CASH, BANK_TRANSFER, CHEQUE, UPI
    reference_no = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    created_by = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    invoice = relationship("Invoice")
    purchase_order = relationship("PurchaseOrder")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    expense_number = Column(String(50), unique=True, index=True, nullable=False)
    category = Column(String(50), nullable=False)  # UTILITIES, MAINTENANCE, TRANSPORT, SALARIES, PACKAGING, MARKETING, OTHER
    description = Column(String(255), nullable=False)
    amount = Column(Float, nullable=False)
    expense_date = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    payment_mode = Column(String(30), default="BANK_TRANSFER", nullable=False)
    reference_no = Column(String(50), nullable=True)
    created_by = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class ProductionCosting(Base):
    __tablename__ = "production_costing"

    id = Column(Integer, primary_key=True, index=True)
    production_order_id = Column(Integer, ForeignKey("production_orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    batch_no = Column(String(50), nullable=False)
    units_produced = Column(Float, nullable=False)
    raw_material_cost = Column(Float, default=0.0, nullable=False)
    packaging_cost = Column(Float, default=0.0, nullable=False)
    direct_labour_cost = Column(Float, default=0.0, nullable=False)
    allocated_overhead_cost = Column(Float, default=0.0, nullable=False)
    total_production_cost = Column(Float, default=0.0, nullable=False)
    cost_per_unit = Column(Float, default=0.0, nullable=False)
    standard_cost_per_unit = Column(Float, default=0.0, nullable=False)
    cost_variance = Column(Float, default=0.0, nullable=False)
    material_variance = Column(Float, default=0.0, nullable=False)
    wastage_variance = Column(Float, default=0.0, nullable=False)
    yield_variance_pct = Column(Float, default=0.0, nullable=False)
    consumption_variances = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    production_order = relationship("ProductionOrder")
    product = relationship("Product")
