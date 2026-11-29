"""Production Planning, Orders, Consumption, and Output models."""

from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.db.base import Base


class ProductionOrder(Base):
    __tablename__ = "production_orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(50), unique=True, index=True, nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    bom_id = Column(Integer, ForeignKey("boms.id"), nullable=False)
    planned_quantity = Column(Float, nullable=False)
    start_date = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    due_date = Column(DateTime, nullable=True)
    status = Column(String(30), default="PLANNED", nullable=False)
    # PLANNED, ISSUED, IN_PROGRESS, COMPLETED, CANCELLED
    actual_output_qty = Column(Float, default=0.0, nullable=False)
    rejected_qty = Column(Float, default=0.0, nullable=False)
    wastage_qty = Column(Float, default=0.0, nullable=False)
    notes = Column(Text, nullable=True)
    created_by = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    completed_at = Column(DateTime, nullable=True)

    product = relationship("Product")
    bom = relationship("BOM")
    consumptions = relationship("ProductionConsumption", back_populates="production_order", cascade="all, delete-orphan")
    outputs = relationship("ProductionOutput", back_populates="production_order", cascade="all, delete-orphan")


class ProductionConsumption(Base):
    __tablename__ = "production_consumption"

    id = Column(Integer, primary_key=True, index=True)
    production_order_id = Column(Integer, ForeignKey("production_orders.id"), nullable=False)
    item_type = Column(String(20), nullable=False)  # "raw_material" | "packaging"
    item_id = Column(Integer, nullable=False)
    item_name = Column(String(100), nullable=False)
    planned_qty = Column(Float, nullable=False)
    actual_consumed_qty = Column(Float, default=0.0, nullable=False)
    unit = Column(String(20), nullable=False)
    unit_cost = Column(Float, default=0.0, nullable=False)
    total_cost = Column(Float, default=0.0, nullable=False)

    production_order = relationship("ProductionOrder", back_populates="consumptions")


class ProductionOutput(Base):
    __tablename__ = "production_outputs"

    id = Column(Integer, primary_key=True, index=True)
    production_order_id = Column(Integer, ForeignKey("production_orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    batch_number = Column(String(50), nullable=False, index=True)
    quantity_produced = Column(Float, nullable=False)
    quantity_rejected = Column(Float, default=0.0, nullable=False)
    quantity_wastage = Column(Float, default=0.0, nullable=False)
    unit_cost = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    production_order = relationship("ProductionOrder", back_populates="outputs")
    product = relationship("Product")
