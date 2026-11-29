"""Executive Dashboard and Analytics API routes."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user
from app.db.session import get_db
from app.models.finance import Expense, Payment, ProductionCosting
from app.models.invoice import Invoice
from app.models.master import Customer, PackagingMaterial, Product, RawMaterial, Supplier
from app.models.production import ProductionOrder
from app.models.purchase import PurchaseOrder
from app.models.sales import SalesOrder
from app.models.user import User

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/metrics")
def get_dashboard_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Calculate real database-derived KPIs across sales, production, inventory, and finance."""
    # Sales
    total_sales = db.query(func.coalesce(func.sum(Invoice.total_amount), 0.0)).filter(Invoice.status != "CANCELLED").scalar()
    
    # 30-day sales
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    month_sales = db.query(func.coalesce(func.sum(Invoice.total_amount), 0.0)).filter(
        Invoice.status != "CANCELLED",
        Invoice.invoice_date >= thirty_days_ago,
    ).scalar()

    # Purchases
    total_purchases = db.query(func.coalesce(func.sum(PurchaseOrder.total_amount), 0.0)).filter(PurchaseOrder.status != "CANCELLED").scalar()

    # Receivables & Payables
    customer_outstanding = db.query(func.coalesce(func.sum(Customer.current_balance), 0.0)).scalar()
    supplier_outstanding = db.query(func.coalesce(func.sum(Supplier.current_balance), 0.0)).scalar()

    # Production
    total_produced_qty = db.query(func.coalesce(func.sum(ProductionOrder.actual_output_qty), 0.0)).scalar()
    total_wastage_qty = db.query(func.coalesce(func.sum(ProductionOrder.wastage_qty), 0.0)).scalar()

    # Inventory Counts & Valuations
    raw_materials = db.query(RawMaterial).all()
    rm_val = sum(r.current_stock * r.average_cost for r in raw_materials)
    low_rm = sum(1 for r in raw_materials if r.current_stock <= r.min_stock)

    products = db.query(Product).all()
    fg_val = sum(p.current_stock * (p.selling_price * 0.6) for p in products)
    low_fg = sum(1 for p in products if p.current_stock <= p.min_stock)

    packaging = db.query(PackagingMaterial).all()
    pm_val = sum(pm.current_stock * pm.purchase_cost for pm in packaging)
    low_pm = sum(1 for pm in packaging if pm.current_stock <= pm.min_stock)

    # Pending Counts
    pending_so = db.query(SalesOrder).filter(SalesOrder.status.in_(["DRAFT", "PENDING_APPROVAL", "APPROVED"])).count()
    pending_po = db.query(PurchaseOrder).filter(PurchaseOrder.status.in_(["DRAFT", "PENDING_APPROVAL", "APPROVED"])).count()
    pending_prd = db.query(ProductionOrder).filter(ProductionOrder.status.in_(["PLANNED", "ISSUED", "IN_PROGRESS"])).count()

    # Expenses
    total_expenses = db.query(func.coalesce(func.sum(Expense.amount), 0.0)).scalar()

    return {
        "total_sales": round(total_sales, 2),
        "monthly_sales": round(month_sales, 2),
        "total_purchases": round(total_purchases, 2),
        "total_expenses": round(total_expenses, 2),
        "customer_outstanding": round(customer_outstanding, 2),
        "supplier_outstanding": round(supplier_outstanding, 2),
        "total_produced_qty": round(total_produced_qty, 2),
        "total_wastage_qty": round(total_wastage_qty, 2),
        "raw_material_stock_val": round(rm_val, 2),
        "finished_goods_stock_val": round(fg_val, 2),
        "packaging_stock_val": round(pm_val, 2),
        "total_inventory_val": round(rm_val + fg_val + pm_val, 2),
        "low_stock_count": low_rm + low_fg + low_pm,
        "pending_sales_orders": pending_so,
        "pending_purchase_orders": pending_po,
        "pending_production_orders": pending_prd,
    }


@router.get("/charts")
def get_dashboard_chart_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Provide historical trend data for Recharts."""
    # Monthly sales last 6 months
    monthly_sales = []
    now = datetime.now(timezone.utc)
    for i in range(5, -1, -1):
        m_start = datetime(now.year, now.month, 1, tzinfo=timezone.utc) - timedelta(days=i * 30)
        m_end = m_start + timedelta(days=30)
        m_name = m_start.strftime("%b %Y")

        val = db.query(func.coalesce(func.sum(Invoice.total_amount), 0.0)).filter(
            Invoice.status != "CANCELLED",
            Invoice.invoice_date >= m_start,
            Invoice.invoice_date < m_end,
        ).scalar()

        purch_val = db.query(func.coalesce(func.sum(PurchaseOrder.total_amount), 0.0)).filter(
            PurchaseOrder.status != "CANCELLED",
            PurchaseOrder.order_date >= m_start,
            PurchaseOrder.order_date < m_end,
        ).scalar()

        monthly_sales.append({
            "month": m_name,
            "sales": round(val, 2),
            "purchases": round(purch_val, 2),
        })

    # Inventory distribution
    raw_materials = db.query(RawMaterial).all()
    rm_val = sum(r.current_stock * r.average_cost for r in raw_materials)
    products = db.query(Product).all()
    fg_val = sum(p.current_stock * (p.selling_price * 0.6) for p in products)
    packaging = db.query(PackagingMaterial).all()
    pm_val = sum(pm.current_stock * pm.purchase_cost for pm in packaging)

    inventory_dist = [
        {"name": "Finished Goods", "value": round(fg_val, 2)},
        {"name": "Raw Materials", "value": round(rm_val, 2)},
        {"name": "Packaging", "value": round(pm_val, 2)},
    ]

    return {
        "monthly_trends": monthly_sales,
        "inventory_distribution": inventory_dist,
    }
