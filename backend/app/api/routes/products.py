"""Product and Category Master API routes."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user, require_store_or_prod
from app.db.session import get_db
from app.models.master import Product, ProductCategory
from app.models.user import User
from app.schemas.master import (
    ProductCategoryCreate,
    ProductCategoryResponse,
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)
from app.services.audit_service import log_audit
from app.services.inventory_service import record_stock_movement

router = APIRouter(prefix="/products", tags=["Products"])


# Categories
@router.get("/categories", response_model=List[ProductCategoryResponse])
def list_categories(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ProductCategory).all()


@router.post("/categories", response_model=ProductCategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    data: ProductCategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_store_or_prod),
):
    if db.query(ProductCategory).filter(ProductCategory.code == data.code).first():
        raise HTTPException(status_code=400, detail="Category code already exists")
    cat = ProductCategory(**data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


# Products
@router.get("", response_model=List[ProductResponse])
def list_products(
    search: Optional[str] = Query(None),
    category_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Product)
    if search:
        query = query.filter((Product.name.ilike(f"%{search}%")) | (Product.code.ilike(f"%{search}%")))
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if status_filter:
        query = query.filter(Product.status == status_filter)
    return query.order_by(Product.name.asc()).all()


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_store_or_prod),
):
    if db.query(Product).filter(Product.code == data.code).first():
        raise HTTPException(status_code=400, detail=f"Product code '{data.code}' already exists")

    product_data = data.model_dump()
    opening_stock = product_data.pop("opening_stock", 0.0)

    product = Product(**product_data, current_stock=0.0)
    db.add(product)
    db.commit()
    db.refresh(product)

    if opening_stock > 0:
        record_stock_movement(
            db=db,
            item_type="finished_good",
            item_id=product.id,
            transaction_type="OPENING_STOCK",
            quantity_in=opening_stock,
            quantity_out=0.0,
            unit_cost=product.selling_price * 0.6,  # Standard estimated baseline cost
            created_by=current_user.username,
            notes="Opening stock entry",
        )
        db.commit()
        db.refresh(product)

    log_audit(
        db=db,
        username=current_user.username,
        action="CREATE_PRODUCT",
        module="MASTER_DATA",
        entity_type="Product",
        entity_id=product.id,
        new_values=data.model_dump(),
    )
    db.commit()
    return product


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    data: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_store_or_prod),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    log_audit(
        db=db,
        username=current_user.username,
        action="UPDATE_PRODUCT",
        module="MASTER_DATA",
        entity_type="Product",
        entity_id=product.id,
        new_values=update_dict,
    )
    db.commit()
    return product
