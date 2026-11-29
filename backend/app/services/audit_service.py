"""Audit trail service for recording append-only compliance logs."""

import json
from typing import Any, Optional
from sqlalchemy.orm import Session
from app.models.audit import AuditLog


def log_audit(
    db: Session,
    username: str,
    action: str,
    module: str,
    entity_type: str,
    entity_id: Any,
    user_id: Optional[int] = None,
    previous_values: Optional[Any] = None,
    new_values: Optional[Any] = None,
    notes: Optional[str] = None,
    ip_address: Optional[str] = None,
) -> AuditLog:
    """Record an audit trail event."""
    prev_str = json.dumps(previous_values, default=str) if previous_values is not None else None
    new_str = json.dumps(new_values, default=str) if new_values is not None else None

    entry = AuditLog(
        user_id=user_id,
        username=username,
        action=action,
        module=module,
        entity_type=entity_type,
        entity_id=str(entity_id),
        previous_values=prev_str,
        new_values=new_str,
        notes=notes,
        ip_address=ip_address,
    )
    db.add(entry)
    db.flush()
    return entry
