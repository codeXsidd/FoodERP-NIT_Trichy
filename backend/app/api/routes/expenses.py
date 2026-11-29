"""Expenses and Factory Overheads API routes."""

import uuid
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_accountant
from app.db.session import get_db
from app.models.finance import Expense
from app.models.user import User
from app.schemas.finance import ExpenseCreate, ExpenseResponse
from app.services.audit_service import log_audit

router = APIRouter(prefix="/expenses", tags=["Expenses"])


@router.get("", response_model=List[ExpenseResponse])
def list_expenses(
    category: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Expense)
    if category:
        query = query.filter(Expense.category == category)
    return query.order_by(Expense.id.desc()).limit(limit).all()


@router.post("", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def create_expense(
    data: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_accountant),
):
    exp_num = f"EXP-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    expense = Expense(
        expense_number=exp_num,
        category=data.category,
        description=data.description,
        amount=data.amount,
        expense_date=data.expense_date or datetime.now(timezone.utc),
        payment_mode=data.payment_mode,
        reference_no=data.reference_no,
        created_by=current_user.username,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_EXPENSE",
        module="FINANCE",
        entity_type="Expense",
        entity_id=expense.id,
        new_values=data.model_dump(),
    )
    db.commit()
    return expense
