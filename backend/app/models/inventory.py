"""Transaction-based Inventory Ledger model."""

from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.db.base import Base


class InventoryLedger(Base):
    """Immutable transaction-based stock movement ledger."""
    __tablename__ = "inventory_ledger"

    id = Column(Integer, primary_key=True, index=True)
    transaction_date = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    item_type = Column(String(30), nullable=False)  # "raw_material" | "packaging" | "finished_good"
    item_id = Column(Integer, nullable=False, index=True)
    item_code = Column(String(50), nullable=False)
    item_name = Column(String(100), nullable=False)
    transaction_type = Column(String(50), nullable=False, index=True)
    # PURCHASE_RECEIPT, MATERIAL_ISSUE, PRODUCTION_OUTPUT, WASTAGE, SALES_DISPATCH, SALES_RETURN, PURCHASE_RETURN, STOCK_ADJUSTMENT
    reference_document = Column(String(100), nullable=True)  # PO-001, PRD-001, INV-001, etc.
    quantity_in = Column(Float, default=0.0, nullable=False)
    quantity_out = Column(Float, default=0.0, nullable=False)
    balance_after = Column(Float, default=0.0, nullable=False)
    unit = Column(String(20), nullable=False)
    unit_cost = Column(Float, default=0.0, nullable=False)
    total_value = Column(Float, default=0.0, nullable=False)
    created_by = Column(String(50), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
