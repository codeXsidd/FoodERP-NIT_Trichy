# FoodERP-NITTrichy — 8-Minute Demo Video Script

**Target:** 7:30–7:55, 1080p screen recording with narration  
**Use:** Only dummy benchmark data. Never show real personal/customer data, secrets or password values on screen.

## Preparation (before recording)

1. From the project root, run database migration: `cd backend; ..\\.venv\\Scripts\\python.exe -m alembic upgrade head; cd ..`.
2. Run `..\\.venv\\Scripts\\python.exe scripts\\seed.py` from the backend directory for standard demo accounts. The default seed contains a Murukku 1 kg example; add the separate Murukku 200 g benchmark product, materials, customers and opening balances before recording.
3. Start the backend and frontend in separate terminals and check that the UI reports backend/database connectivity.
4. Prepare six accounts: Admin, Owner, Salesman, Storekeeper, Production Manager and Accountant. Demo passwords are local-only; change them before using non-demo data.

## Timed Walkthrough

### 0:00–0:35 — Introduction
**Show:** Login and dashboard.

**Say:** “FoodERP is an Order-to-Audit ERP prototype for a small packaged-food manufacturer. It connects purchasing, stock, recipe-based production, sales, GST invoicing, dispatch, collections, costing and audit reports. The stack is React, FastAPI and local SQLite.”

### 0:35–1:05 — Roles
**Show:** Admin navigation, then Owner dashboard/reports/audit navigation.

**Say:** “Access is role-based. Admin manages approvals and users; Salesman creates customer orders; Storekeeper handles stock, GRNs and dispatch; Production Manager maintains BOMs and executes batches; Accountant manages invoices, payments and expenses. Owner is restricted to read-only dashboard, reports and audit views.”

### 1:05–1:45 — Benchmark setup
**Show:** Murukku 200 g product, Retailer A in Tamil Nadu, Distributor B in Karnataka, raw materials, packaging and BOM.

**Say:** “Opening stock is 100 kg flour at ₹42/kg, 30 litres oil, 5 kg spice, 500 pouches, 30 cartons and 50 finished packets. The BOM expects 200 packets from 40 kg flour, 10 litres oil, 1.2 kg spice, 200 pouches and 10 cartons.”

### 1:45–2:25 — Purchase and GRN
**Show:** PO for 60 kg flour at ₹45/kg; approve and receive the GRN.

**Say:** “The GRN posts the accepted receipt to the stock ledger. Moving weighted-average flour valuation becomes ₹43.125 per kg and the flour balance becomes 160 kg.”

### 2:25–3:35 — Production and variance
**Show:** Production order for 200 packets. Enter 40 kg flour, 10.5 litres oil, 1.2 kg spice, 194 pouches and 9 cartons consumed; output 188 good packets; labour ₹1,200 and overhead ₹600.

**Say:** “Six damaged pouches are included in packaging consumption. The batch produces 188 good packets, a 6% yield shortfall. Oil consumption is 5% above the 10-litre BOM quantity.”

**Show:** Flour 120 kg, oil 19.5 L, spice 3.8 kg, pouches 306, cartons 21, finished stock 238. Show costings: batch cost ₹5,855 and cost per good packet about ₹31.14.

### 3:35–4:45 — Retailer A invoice and dispatch
**Show:** Salesman creates/submits a 150-packet Retailer A order. Admin approves. Accountant generates invoice.

**Say:** “At the benchmark's 5% exercise GST rate, taxable value is ₹7,500, CGST is ₹187.50, SGST is ₹187.50 and invoice total is ₹7,875.”

**Show:** Storekeeper dispatches 150 packets. Finished stock reduces from 238 to 88 packets.

### 4:45–5:35 — Distributor B stock shortage
**Show:** Salesman creates/submits a 120-packet Distributor B order. Admin selects **Check Stock**.

**Say:** “After Retailer A's dispatch, only 88 packets are available against 120 requested. The stock-check reports a 32-packet shortage before approval. Admin can decide whether to hold the order or approve it as a backorder.”

**Show:** Requested 120, available 88, shortage 32. Existing invoice tests also cover inter-state IGST calculation.

### 5:35–6:15 — Payment and outstanding
**Show:** Accountant records a ₹4,000 receipt against Retailer A's invoice.

**Say:** “The receipt is allocated to the invoice. The remaining invoice and customer outstanding is ₹3,875.”

### 6:15–7:05 — Ledger and costing
**Show:** Batch costing and inventory ledger.

**Say:** “Batch cost is ₹5,855: flour ₹1,725, oil ₹1,470, spice ₹240, pouches ₹485, cartons ₹135, labour ₹1,200 and overhead ₹600. Divided by 188 good packets, the actual cost is approximately ₹31.14 per packet. Each stock movement carries its source reference.”

### 7:05–7:45 — Reports and close
**Show:** GST summary, sales CSV, inventory ledger CSV and audit trail.

**Say:** “The workflow links the business documents to stock movements, production cost, collections and audit records. This completes the NIT Trichy Murukku 200 g benchmark walkthrough.”

## Recording Checklist

- [ ] Duration is under 8 minutes.
- [ ] Show all six roles at least briefly, without showing password values.
- [ ] Show exact benchmark stock balances and variances.
- [ ] Show the Distributor B 32-packet shortage check.
- [ ] Show the ₹7,875 invoice and ₹3,875 outstanding.
- [ ] Show the ₹5,855 batch cost and ₹31.14 unit cost.
- [ ] Show source-linked ledger rows and downloadable reports.
- [ ] Upload as Unlisted and add the video URL to the final submission form.
