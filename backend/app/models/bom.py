"""Bill of Materials (BOM) models with versioning."""

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.db.base import Base


class BOM(Base):
    __tablename__ = "boms"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    version = Column(String(20), default="v1.0", nullable=False)
    effective_date = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    expected_yield = Column(Float, default=1.0, nullable=False)  # Finished product units yield
    standard_wastage_pct = Column(Float, default=2.0, nullable=False)
    standard_cost = Column(Float, default=0.0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    product = relationship("Product")
    items = relationship("BOMItem", back_populates="bom", cascade="all, delete-orphan")


class BOMItem(Base):
    __tablename__ = "bom_items"

    id = Column(Integer, primary_key=True, index=True)
    bom_id = Column(Integer, ForeignKey("boms.id"), nullable=False)
    item_type = Column(String(20), nullable=False)  # "raw_material" | "packaging"
    raw_material_id = Column(Integer, ForeignKey("raw_materials.id"), nullable=True)
    packaging_material_id = Column(Integer, ForeignKey("packaging_materials.id"), nullable=True)
    quantity = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False)
    standard_cost = Column(Float, default=0.0, nullable=False)

    bom = relationship("BOM", back_populates="items")
    raw_material = relationship("RawMaterial")
    packaging_material = relationship("PackagingMaterial")
