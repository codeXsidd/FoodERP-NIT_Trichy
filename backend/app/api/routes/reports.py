"""Financial and Audit Reports with CSV Export API routes."""

import csv
import io
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user
from app.db.session import get_db
from app.models.audit import AuditLog
from app.models.finance import Expense, Payment, ProductionCosting
from app.models.inventory import InventoryLedger
from app.models.invoice import Invoice
from app.models.master import Customer, Product, Supplier
from app.models.production import ProductionOrder
from app.models.purchase import PurchaseOrder
from app.models.sales import SalesOrder
from app.models.user import User

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/sales/csv")
def export_sales_report_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export sales invoice ledger to CSV."""
    invoices = db.query(Invoice).order_by(Invoice.id.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Invoice Number", "Date", "Customer Name", "Customer GSTIN", "Place of Supply",
        "Taxable Amount", "CGST", "SGST", "IGST", "Total Amount", "Paid Amount", "Outstanding", "Status"
    ])

    for inv in invoices:
        writer.writerow([
            inv.invoice_number,
            inv.invoice_date.strftime("%Y-%m-%d"),
            inv.customer.name if inv.customer else "",
            inv.customer_gstin or "",
            inv.place_of_supply,
            inv.taxable_amount,
            inv.cgst_amount,
            inv.sgst_amount,
            inv.igst_amount,
            inv.total_amount,
            inv.paid_amount,
            inv.outstanding_amount,
            inv.status,
        ])

    response = Response(content=output.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=sales_report.csv"
    return response


@router.get("/inventory/csv")
def export_inventory_ledger_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export inventory movement transactions to CSV."""
    records = db.query(InventoryLedger).order_by(InventoryLedger.id.desc()).limit(1000).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Date", "Item Type", "Item Code", "Item Name", "Transaction Type",
        "Reference", "Qty In", "Qty Out", "Balance After", "Unit", "Unit Cost", "Total Value", "Created By"
    ])

    for r in records:
        writer.writerow([
            r.id,
            r.transaction_date.strftime("%Y-%m-%d %H:%M"),
            r.item_type,
            r.item_code,
            r.item_name,
            r.transaction_type,
            r.reference_document or "",
            r.quantity_in,
            r.quantity_out,
            r.balance_after,
            r.unit,
            r.unit_cost,
            r.total_value,
            r.created_by,
        ])

    response = Response(content=output.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=inventory_ledger.csv"
    return response


@router.get("/gst-summary")
def get_gst_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate GST Tax Reconciliation Summary."""
    invoices = db.query(Invoice).filter(Invoice.status != "CANCELLED").all()
    cgst_tot = sum(i.cgst_amount for i in invoices)
    sgst_tot = sum(i.sgst_amount for i in invoices)
    igst_tot = sum(i.igst_amount for i in invoices)
    taxable_tot = sum(i.taxable_amount for i in invoices)
    grand_tot = sum(i.total_amount for i in invoices)

    return {
        "invoice_count": len(invoices),
        "total_taxable_value": round(taxable_tot, 2),
        "total_cgst": round(cgst_tot, 2),
        "total_sgst": round(sgst_tot, 2),
        "total_igst": round(igst_tot, 2),
        "total_tax_collected": round(cgst_tot + sgst_tot + igst_tot, 2),
        "grand_total": round(grand_tot, 2),
    }
