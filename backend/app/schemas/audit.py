"""Audit Trail Log schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    username: str
    action: str
    module: str
    entity_type: str
    entity_id: str
    timestamp: datetime
    previous_values: Optional[str] = None
    new_values: Optional[str] = None
    ip_address: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True
