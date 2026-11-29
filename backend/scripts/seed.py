"""Idempotent database seed script for FoodERP-NITTrichy."""

import os
import sys
from pathlib import Path

# Allow running directly from project root or backend/
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.core.security import hash_password
from app.db.session import get_session_factory
from app.models.bom import BOM, BOMItem
from app.models.master import (
    Customer,
    PackagingMaterial,
    Product,
    ProductCategory,
    RawMaterial,
    Supplier,
    UnitOfMeasure,
)
from app.models.production import ProductionOrder
from app.models.purchase import GoodsReceipt, GoodsReceiptItem, PurchaseItem, PurchaseOrder
from app.models.sales import SalesOrder, SalesOrderItem
from app.models.user import User, UserRole
from app.services.inventory_service import record_stock_movement


def seed_database() -> None:
    """Populate initial demo data safely without duplicating existing records."""
    SessionLocal = get_session_factory()
    db = SessionLocal()

    try:
        if db.query(User).first():
            # Existing databases created by v2.0 may not have the Owner account.
            # Add it once without reseeding or overwriting existing business data.
            owner = db.query(User).filter(User.username == "owner").first()
            if owner is None:
                db.add(User(
                    username="owner",
                    email="owner@fooderp.local",
                    full_name="Factory Owner",
                    hashed_password=hash_password("owner123"),
                    role=UserRole.OWNER,
                    is_active=True,
                ))
                db.commit()
                print("Added missing Owner demo account: owner / owner123")
            print("Database already contains users. Existing business data was preserved.")
            return

        print("Seeding FoodERP database...")

        # 1. Users (5 roles)
        users_data = [
            ("admin", "admin@fooderp.local", "System Administrator", "admin123", UserRole.ADMIN),
            ("owner", "owner@fooderp.local", "Managing Owner", "owner123", UserRole.OWNER),
            ("salesman", "sales@fooderp.local", "Karthik Rajan", "sales123", UserRole.SALESMAN),
            ("storekeeper", "store@fooderp.local", "Murugan Vel", "store123", UserRole.STOREKEEPER),
            ("production", "prod@fooderp.local", "Senthil Kumar", "prod123", UserRole.PRODUCTION_MANAGER),
            ("accountant", "accounts@fooderp.local", "Meenakshi Sundaram", "acc123", UserRole.ACCOUNTANT),
            ("owner", "owner@fooderp.local", "Factory Owner", "owner123", UserRole.OWNER),
        ]
        user_map = {}
        for username, email, full_name, pwd, role in users_data:
            u = User(
                username=username,
                email=email,
                full_name=full_name,
                hashed_password=hash_password(pwd),
                role=role,
                is_active=True,
            )
            db.add(u)
            db.flush()
            user_map[username] = u

        # 2. Units of Measure
        units_data = [
            ("KG", "Kilogram", "kg", "kg", 1.0),
            ("G", "Gram", "g", "kg", 0.001),
            ("L", "Litre", "L", "L", 1.0),
            ("PCS", "Piece", "pcs", "pcs", 1.0),
            ("PKT", "Packet", "pkt", "pkt", 1.0),
            ("BOX", "Master Box", "box", "box", 1.0),
        ]
        for code, name, symbol, base_unit, factor in units_data:
            db.add(UnitOfMeasure(code=code, name=name, symbol=symbol, base_unit=base_unit, conversion_factor=factor))

        # 3. Suppliers
        suppliers_data = [
            ("SUP-001", "Cauvery Agro Mills", "Ramesh Iyer", "9842100001", "cauvery@example.com", "14 Rice Mill Road, Thanjavur, Tamil Nadu", "33AABCC1234A1Z5", "Net 15"),
            ("SUP-002", "Madurai Spice Traders", "Selvam P", "9842100002", "maduraispice@example.com", "88 Market Street, Madurai, Tamil Nadu", "33AADCM5678B1Z2", "Net 30"),
            ("SUP-003", "Trichy PackTech Pvt Ltd", "Anand S", "9842100003", "packtech@example.com", "Plot 12 Industrial Estate, Tiruchirappalli, Tamil Nadu", "33AAACT9012C1Z9", "Net 30"),
        ]
        suppliers = []
        for code, name, cp, phone, email, addr, gstin, terms in suppliers_data:
            s = Supplier(
                code=code, name=name, contact_person=cp, phone=phone, email=email,
                address=addr, gstin=gstin, payment_terms=terms, status="ACTIVE",
            )
            db.add(s)
            db.flush()
            suppliers.append(s)

        # 4. Customers (4 Tamil Nadu intra-state + 1 Karnataka inter-state)
        customers_data = [
            ("CUST-001", "Sri Lakshmi Super Market", "Venkatesh N", "9840100001", "lakshmi@example.com", "22 Big Bazaar Street, Tiruchirappalli, Tamil Nadu", "Tamil Nadu", "33AAACL1111A1Z1", 100000.0),
            ("CUST-002", "Annapoorna Departmental Store", "Balaji R", "9840100002", "annapoorna@example.com", "45 Cross Cut Road, Coimbatore, Tamil Nadu", "Tamil Nadu", "33AAACA2222B1Z2", 150000.0),
            ("CUST-003", "Kaveri Grocers & Mart", "Prakash K", "9840100003", "kaveri@example.com", "10 West Masi Street, Madurai, Tamil Nadu", "Tamil Nadu", "33AAACK3333C1Z3", 75000.0),
            ("CUST-004", "Chennai Fresh Foods", "Aravind M", "9840100004", "chennaifresh@example.com", "108 Anna Salai, Chennai, Tamil Nadu", "Tamil Nadu", "33AAACC4444D1Z4", 200000.0),
            ("CUST-005", "Nandini Retail Bengaluru", "Suresh B", "9845100005", "nandini@example.com", "19 Indiranagar 100ft Road, Bengaluru, Karnataka", "Karnataka", "29AAACN5555E1Z5", 120000.0),
        ]
        customers = []
        for code, name, cp, phone, email, addr, state, gstin, limit in customers_data:
            c = Customer(
                code=code, name=name, contact_person=cp, phone=phone, email=email,
                billing_address=addr, shipping_address=addr, state=state, gstin=gstin,
                credit_limit=limit, status="ACTIVE",
            )
            db.add(c)
            db.flush()
            customers.append(c)

        # 5. Product Categories
        cat_savory = ProductCategory(code="SAVOURY", name="Traditional Savouries", description="South Indian crispy snacks")
        cat_masala = ProductCategory(code="MASALA", name="Spice Powders", description="Authentic roasted masala blends")
        db.add_all([cat_savory, cat_masala])
        db.flush()

        # 6. Finished Products
        products_data = [
            ("FG-001", "Murukku 1kg", cat_savory.id, "Traditional Kai Murukku 1kg family pack", "SKU-MUR-1000", "Packet", 240.0, "21069099", 12.0, 25.0),
            ("FG-002", "Ribbon Pakoda 500g", cat_savory.id, "Crispy besan ribbon pakoda 500g", "SKU-RIB-500", "Packet", 130.0, "21069099", 12.0, 30.0),
            ("FG-003", "Sambar Powder 500g", cat_masala.id, "Roasted coriander & chilli sambar powder", "SKU-SAM-500", "Packet", 180.0, "09109100", 5.0, 40.0),
            ("FG-004", "Rasam Powder 250g", cat_masala.id, "Pepper cumin aromatic rasam powder", "SKU-RAS-250", "Packet", 95.0, "09109100", 5.0, 40.0),
            ("FG-005", "Kara Boondi 500g", cat_savory.id, "Spiced fried gram flour boondi", "SKU-BOO-500", "Packet", 125.0, "21069099", 12.0, 25.0),
        ]
        products = []
        for code, name, cat_id, desc, sku, unit, price, hsn, gst, min_s in products_data:
            p = Product(
                code=code, name=name, category_id=cat_id, description=desc, sku=sku,
                unit=unit, selling_price=price, hsn_code=hsn, gst_rate=gst, min_stock=min_s,
                current_stock=0.0, status="ACTIVE",
            )
            db.add(p)
            db.flush()
            products.append(p)

        # 7. Raw Materials
        raw_materials_data = [
            ("RM-001", "Rice Flour", "Flour", "Kg", "Kg", 1.0, 52.0, 50.0, suppliers[0].id),
            ("RM-002", "Gram Flour (Besan)", "Flour", "Kg", "Kg", 1.0, 85.0, 40.0, suppliers[0].id),
            ("RM-003", "Dairy Butter", "Dairy", "Kg", "Kg", 1.0, 460.0, 15.0, suppliers[0].id),
            ("RM-004", "Refined Groundnut Oil", "Oil", "L", "L", 1.0, 165.0, 30.0, suppliers[1].id),
            ("RM-005", "Iodized Salt & Spices", "Seasoning", "Kg", "Kg", 1.0, 28.0, 25.0, suppliers[1].id),
        ]
        rms = []
        for code, name, cat, pu, bu, conv, cost, min_s, sup_id in raw_materials_data:
            rm = RawMaterial(
                code=code, name=name, category=cat, purchase_unit=pu, base_unit=bu,
                unit_conversion_ratio=conv, average_cost=cost, min_stock=min_s,
                current_stock=0.0, supplier_id=sup_id, status="ACTIVE",
            )
            db.add(rm)
            db.flush()
            rms.append(rm)

        # 8. Packaging Materials
        pkg_data = [
            ("PM-001", "1kg Food-Grade Pouch", "Piece", 6.5, 100.0),
            ("PM-002", "500g Food-Grade Pouch", "Piece", 4.0, 150.0),
            ("PM-003", "Corrugated Master Box", "Piece", 28.0, 50.0),
        ]
        pkgs = []
        for code, name, unit, cost, min_s in pkg_data:
            pm = PackagingMaterial(
                code=code, name=name, unit=unit, purchase_cost=cost,
                min_stock=min_s, current_stock=0.0, status="ACTIVE",
            )
            db.add(pm)
            db.flush()
            pkgs.append(pm)

        # 9. Opening Stock via Ledger Service
        opening_rm_qty = [200.0, 150.0, 40.0, 120.0, 80.0]
        for rm, qty in zip(rms, opening_rm_qty):
            record_stock_movement(
                db=db, item_type="raw_material", item_id=rm.id,
                transaction_type="OPENING_STOCK", quantity_in=qty, quantity_out=0.0,
                unit_cost=rm.average_cost, created_by="admin",
                reference_document="OPENING-2026", notes="Initial opening raw material stock",
            )

        opening_pkg_qty = [500.0, 600.0, 120.0]
        for pm, qty in zip(pkgs, opening_pkg_qty):
            record_stock_movement(
                db=db, item_type="packaging", item_id=pm.id,
                transaction_type="OPENING_STOCK", quantity_in=qty, quantity_out=0.0,
                unit_cost=pm.purchase_cost, created_by="admin",
                reference_document="OPENING-2026", notes="Initial opening packaging stock",
            )

        opening_fg_qty = [60.0, 50.0, 80.0, 70.0, 45.0]
        for prod, qty in zip(products, opening_fg_qty):
            record_stock_movement(
                db=db, item_type="finished_good", item_id=prod.id,
                transaction_type="OPENING_STOCK", quantity_in=qty, quantity_out=0.0,
                unit_cost=round(prod.selling_price * 0.65, 2), created_by="admin",
                reference_document="OPENING-2026", notes="Initial opening finished goods stock",
            )

        # 10. BOM for Murukku 1kg (Yield: 10 packets)
        bom_items_spec = [
            ("raw_material", rms[0].id, None, 6.5, "Kg", 6.5 * rms[0].average_cost),
            ("raw_material", rms[1].id, None, 2.0, "Kg", 2.0 * rms[1].average_cost),
            ("raw_material", rms[2].id, None, 0.8, "Kg", 0.8 * rms[2].average_cost),
            ("raw_material", rms[3].id, None, 1.5, "L", 1.5 * rms[3].average_cost),
            ("raw_material", rms[4].id, None, 0.2, "Kg", 0.2 * rms[4].average_cost),
            ("packaging", None, pkgs[0].id, 10.0, "Piece", 10.0 * pkgs[0].purchase_cost),
        ]
        total_bom_cost = sum(item[5] for item in bom_items_spec)
        bom = BOM(
            product_id=products[0].id,
            version="v1.0",
            expected_yield=10.0,
            standard_wastage_pct=2.0,
            standard_cost=round(total_bom_cost, 2),
            is_active=True,
            notes="Standard batch recipe for 10x 1kg Murukku packets",
        )
        db.add(bom)
        db.flush()

        for item_type, rm_id, pm_id, qty, unit, std_cost in bom_items_spec:
            db.add(BOMItem(
                bom_id=bom.id,
                item_type=item_type,
                raw_material_id=rm_id,
                packaging_material_id=pm_id,
                quantity=qty,
                unit=unit,
                standard_cost=round(std_cost, 2),
            ))

        # 11. Sample Purchase Order (APPROVED -> RECEIVED) + GRN
        po = PurchaseOrder(
            po_number="PO-2026-0001",
            supplier_id=suppliers[0].id,
            status="RECEIVED",
            subtotal=5200.0,
            tax_amount=260.0,
            total_amount=5460.0,
            notes="Sample Rice Flour replenishment order",
            created_by="storekeeper",
            approved_by="admin",
        )
        db.add(po)
        db.flush()

        po_item = PurchaseItem(
            po_id=po.id,
            item_type="raw_material",
            raw_material_id=rms[0].id,
            item_name=rms[0].name,
            quantity=100.0,
            received_quantity=100.0,
            unit="Kg",
            unit_price=52.0,
            tax_rate=5.0,
            tax_amount=260.0,
            total_amount=5460.0,
        )
        db.add(po_item)
        db.flush()

        grn = GoodsReceipt(
            grn_number="GRN-2026-0001",
            po_id=po.id,
            supplier_id=suppliers[0].id,
            supplier_invoice_no="INV-CAU-901",
            vehicle_no="TN45AB1234",
            status="RECEIVED",
            total_accepted_value=5200.0,
            notes="Quality checked & accepted",
            created_by="storekeeper",
        )
        db.add(grn)
        db.flush()

        db.add(GoodsReceiptItem(
            grn_id=grn.id,
            po_item_id=po_item.id,
            item_type="raw_material",
            item_id=rms[0].id,
            item_name=rms[0].name,
            received_qty=100.0,
            accepted_qty=100.0,
            rejected_qty=0.0,
            unit="Kg",
            unit_price=52.0,
        ))
        record_stock_movement(
            db=db, item_type="raw_material", item_id=rms[0].id,
            transaction_type="PURCHASE_RECEIPT", quantity_in=100.0, quantity_out=0.0,
            unit_cost=52.0, created_by="storekeeper",
            reference_document=grn.grn_number, notes="Sample GRN stock receipt",
        )

        # 12. Sample Production Order (PLANNED)
        prod_order = ProductionOrder(
            order_number="PROD-2026-0001",
            product_id=products[0].id,
            bom_id=bom.id,
            planned_quantity=20.0,
            status="PLANNED",
            notes="Scheduled batch for Trichy retail demand",
            created_by="production",
        )
        db.add(prod_order)

        # 13. Sample Sales Order (APPROVED)
        so_qty = 10.0
        so_unit_price = products[0].selling_price
        so_sub = so_qty * so_unit_price
        so_tax = round(so_sub * (products[0].gst_rate / 100.0), 2)
        so = SalesOrder(
            order_number="SO-2026-0001",
            customer_id=customers[0].id,
            salesman_id=user_map["salesman"].id,
            delivery_address=customers[0].shipping_address,
            status="APPROVED",
            subtotal=so_sub,
            discount_amount=0.0,
            tax_amount=so_tax,
            total_amount=round(so_sub + so_tax, 2),
            notes="Sample approved order ready for GST invoicing",
            created_by="salesman",
            approved_by="admin",
        )
        db.add(so)
        db.flush()

        db.add(SalesOrderItem(
            order_id=so.id,
            product_id=products[0].id,
            quantity=so_qty,
            unit_price=so_unit_price,
            discount_pct=0.0,
            tax_rate=products[0].gst_rate,
            tax_amount=so_tax,
            total_amount=round(so_sub + so_tax, 2),
        ))

        db.commit()
        print("Seed completed successfully!")
        print("Demo accounts:")
        print("  admin / admin123 (ADMIN)")
        print("  salesman / sales123 (SALESMAN)")
        print("  storekeeper / store123 (STOREKEEPER)")
        print("  production / prod123 (PRODUCTION_MANAGER)")
        print("  accountant / acc123 (ACCOUNTANT)")
        print("  owner / owner123 (OWNER - read-only overview, reports and audit)")

    except Exception as exc:
        db.rollback()
        print(f"Seed failed: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
