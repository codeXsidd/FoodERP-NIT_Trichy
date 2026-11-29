"""Append-only Audit Log model."""

from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String, Text
from app.db.base import Base


class AuditLog(Base):
    """Immutable audit trail log for every business operation."""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    username = Column(String(50), nullable=False, index=True)
    action = Column(String(50), nullable=False, index=True)  # CREATE, UPDATE, DELETE, APPROVE, REJECT, DISPATCH, RECEIVE, LOGIN
    module = Column(String(50), nullable=False, index=True)  # AUTH, INVENTORY, PURCHASE, BOM, PRODUCTION, SALES, INVOICE, PAYMENT
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(String(50), nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    previous_values = Column(Text, nullable=True)
    new_values = Column(Text, nullable=True)
    ip_address = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
