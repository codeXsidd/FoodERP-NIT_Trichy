"""Units of Measurement API routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_admin
from app.db.session import get_db
from app.models.master import UnitOfMeasure
from app.models.user import User
from app.schemas.master import UnitCreate, UnitResponse

router = APIRouter(prefix="/units", tags=["Units"])


@router.get("", response_model=List[UnitResponse])
def list_units(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(UnitOfMeasure).all()


@router.post("", response_model=UnitResponse, status_code=status.HTTP_201_CREATED)
def create_unit(
    data: UnitCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    if db.query(UnitOfMeasure).filter(UnitOfMeasure.code == data.code).first():
        raise HTTPException(status_code=400, detail="Unit code already exists")
    unit = UnitOfMeasure(**data.model_dump())
    db.add(unit)
    db.commit()
    db.refresh(unit)
    return unit
