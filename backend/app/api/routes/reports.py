"""Financial and Audit Reports with CSV and PDF Export API routes."""

import csv
import io
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.core.permissions import get_current_user
from app.db.session import get_db
from app.models.finance import Payment, ProductionCosting
from app.models.inventory import InventoryLedger
from app.models.invoice import Invoice
from app.models.master import Customer, PackagingMaterial, Product, RawMaterial, Supplier
from app.models.purchase import PurchaseOrder
from app.models.user import User
from app.services.pdf_service import generate_text_pdf

router = APIRouter(prefix="/reports", tags=["Reports"])


def _csv_response(rows: list, headers: list, filename: str) -> Response:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(headers)
    writer.writerows(rows)
    response = Response(content=output.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    return response


@router.get("/sales/csv")
def export_sales_report_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export sales invoice register to CSV."""
    invoices = db.query(Invoice).order_by(Invoice.id.desc()).all()
    rows = [
        [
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
        ]
        for inv in invoices
    ]
    return _csv_response(
        rows,
        [
            "Invoice Number", "Date", "Customer Name", "Customer GSTIN", "Place of Supply",
            "Taxable Amount", "CGST", "SGST", "IGST", "Total Amount", "Paid Amount", "Outstanding", "Status",
        ],
        "sales_register.csv",
    )


@router.get("/purchases/csv")
def export_purchase_register_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export purchase order register to CSV."""
    pos = db.query(PurchaseOrder).order_by(PurchaseOrder.id.desc()).all()
    rows = [
        [
            po.po_number,
            po.order_date.strftime("%Y-%m-%d"),
            po.supplier.name if po.supplier else "",
            po.subtotal,
            po.tax_amount,
            po.total_amount,
            po.status,
            po.created_by,
        ]
        for po in pos
    ]
    return _csv_response(
        rows,
        ["PO Number", "Date", "Supplier", "Subtotal", "Tax", "Total Amount", "Status", "Created By"],
        "purchase_register.csv",
    )


@router.get("/stock-summary/csv")
def export_stock_summary_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export current stock summary across Raw Materials, Packaging, and Finished Goods."""
    rows = []
    for rm in db.query(RawMaterial).order_by(RawMaterial.code.asc()).all():
        rows.append(["Raw Material", rm.code, rm.name, rm.current_stock, rm.base_unit, rm.average_cost, round(rm.current_stock * rm.average_cost, 2)])
    for pm in db.query(PackagingMaterial).order_by(PackagingMaterial.code.asc()).all():
        rows.append(["Packaging", pm.code, pm.name, pm.current_stock, pm.unit, pm.purchase_cost, round(pm.current_stock * pm.purchase_cost, 2)])
    for fg in db.query(Product).order_by(Product.code.asc()).all():
        unit_val = round(fg.selling_price * 0.6, 2)
        rows.append(["Finished Good", fg.code, fg.name, fg.current_stock, fg.unit, unit_val, round(fg.current_stock * unit_val, 2)])

    return _csv_response(
        rows,
        ["Category", "Code", "Item Name", "Current Stock", "Unit", "Unit Rate", "Total Value"],
        "stock_summary.csv",
    )


@router.get("/inventory/csv")
def export_inventory_ledger_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export immutable inventory movement ledger to CSV."""
    records = db.query(InventoryLedger).order_by(InventoryLedger.id.desc()).limit(1000).all()
    rows = [
        [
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
        ]
        for r in records
    ]
    return _csv_response(
        rows,
        [
            "ID", "Date", "Item Type", "Item Code", "Item Name", "Transaction Type",
            "Reference", "Qty In", "Qty Out", "Balance After", "Unit", "Unit Cost", "Total Value", "Created By",
        ],
        "inventory_ledger.csv",
    )


@router.get("/production-variance/csv")
def export_production_variance_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export production batch costing, cost per packet, and variance report to CSV."""
    costings = db.query(ProductionCosting).order_by(ProductionCosting.id.desc()).all()
    rows = [
        [
            c.batch_no,
            c.production_order_id,
            c.units_produced,
            c.raw_material_cost,
            c.packaging_cost,
            c.direct_labour_cost,
            c.allocated_overhead_cost,
            c.total_production_cost,
            c.cost_per_unit,
            c.standard_cost_per_unit,
            c.cost_variance,
            c.yield_variance_pct,
            "; ".join(
                f"{name}={values.get('variance_pct')}%"
                for name, values in (c.consumption_variances or {}).items()
            ),
        ]
        for c in costings
    ]
    return _csv_response(
        rows,
        [
            "Batch No", "Production Order ID", "Good Units", "RM Cost", "Packaging Cost",
            "Labour Cost", "Overhead Cost", "Total Cost", "Cost Per Packet", "Standard Cost",
            "Cost Variance", "Yield Variance %", "Material Consumption Variances",
        ],
        "production_variance.csv",
    )


@router.get("/collections/csv")
def export_collections_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export payment collections and payouts register to CSV."""
    payments = db.query(Payment).order_by(Payment.id.desc()).all()
    rows = [
        [
            p.payment_number,
            p.payment_date.strftime("%Y-%m-%d"),
            p.payment_type,
            p.entity_name,
            p.invoice_id or "",
            p.amount,
            p.payment_mode,
            p.reference_no or "",
            p.created_by,
        ]
        for p in payments
    ]
    return _csv_response(
        rows,
        ["Payment Number", "Date", "Type", "Party", "Invoice ID", "Amount", "Mode", "Reference", "Recorded By"],
        "collections_register.csv",
    )


@router.get("/outstanding/csv")
def export_outstanding_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export customer receivables and supplier payables outstanding balances to CSV."""
    rows = []
    for c in db.query(Customer).order_by(Customer.code.asc()).all():
        rows.append(["Customer Receivable", c.code, c.name, c.state, c.current_balance])
    for s in db.query(Supplier).order_by(Supplier.code.asc()).all():
        rows.append(["Supplier Payable", s.code, s.name, "-", s.current_balance])

    return _csv_response(
        rows,
        ["Party Type", "Code", "Name", "State", "Outstanding Balance"],
        "outstanding_balances.csv",
    )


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


@router.get("/audit-summary/pdf")
def export_audit_summary_pdf(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export executive Order-to-Audit Summary PDF report."""
    invoices = db.query(Invoice).filter(Invoice.status != "CANCELLED").all()
    costings = db.query(ProductionCosting).order_by(ProductionCosting.id.desc()).all()
    customers = db.query(Customer).all()
    payments = db.query(Payment).filter(Payment.payment_type == "CUSTOMER_RECEIPT").all()

    taxable_tot = round(sum(i.taxable_amount for i in invoices), 2)
    cgst_tot = round(sum(i.cgst_amount for i in invoices), 2)
    sgst_tot = round(sum(i.sgst_amount for i in invoices), 2)
    igst_tot = round(sum(i.igst_amount for i in invoices), 2)
    grand_tot = round(sum(i.total_amount for i in invoices), 2)
    collected_tot = round(sum(p.amount for p in payments), 2)
    outstanding_tot = round(sum(c.current_balance for c in customers), 2)

    lines = [
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} by {current_user.username}",
        "",
        "1. GST & SALES SUMMARY",
        f"   Invoices Issued : {len(invoices)}",
        f"   Taxable Value   : INR {taxable_tot:.2f}",
        f"   CGST / SGST     : INR {cgst_tot:.2f} / INR {sgst_tot:.2f}",
        f"   IGST            : INR {igst_tot:.2f}",
        f"   Grand Total     : INR {grand_tot:.2f}",
        "",
        "2. COLLECTIONS & OUTSTANDING",
        f"   Total Collected : INR {collected_tot:.2f}",
        f"   Customer Due    : INR {outstanding_tot:.2f}",
        "",
        "3. PRODUCTION COSTING & VARIANCE",
    ]
    if not costings:
        lines.append("   No completed production batches recorded.")
    else:
        for c in costings[:15]:
            lines.append(
                f"   Batch {c.batch_no}: {c.units_produced} units | Total INR {c.total_production_cost:.2f} | "
                f"Cost/Packet INR {c.cost_per_unit:.2f} | Var INR {c.cost_variance:+.2f}"
            )

    pdf_bytes = generate_text_pdf("FoodERP-NITTrichy Order-to-Audit Summary Report", lines)
    response = Response(content=pdf_bytes, media_type="application/pdf")
    response.headers["Content-Disposition"] = "attachment; filename=fooderp_audit_summary.pdf"
    return response
