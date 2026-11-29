# FoodERP-NITTrichy — 8-Minute Demo Video Script

**Target length:** 7:30–7:55  
**Format:** Unlisted screen recording, 1080p, microphone narration  
**Scenario:** Exact Murukku 200 g benchmark from the NIT Trichy problem statement  
**Important:** Use only the dummy benchmark records. Do not show real personal, customer or company data.

## Before recording (not part of the 8 minutes)

1. From the repository root, activate the project virtual environment.
2. Apply migrations with `python -m alembic upgrade head` from `backend/`.
3. Run the demo seed script if using the sample environment. Create the benchmark-specific Murukku 200 g master data and opening balances as shown in the benchmark checklist; the generic seed currently contains a Murukku 1 kg example and is not a substitute for the 200 g benchmark.
4. Start FastAPI and Vite in separate terminals.
5. Confirm the backend and SQLite health indicators are connected.
6. Prepare the five role sessions/credentials. The seeded local demo accounts are development-only and must be changed for any non-demo deployment.

## Timed walkthrough

### 0:00–0:35 — Introduction

**Show:** FoodERP login and dashboard.

**Say:** “FoodERP is an Order-to-Audit ERP prototype for a small South Indian packaged-snack manufacturer. It connects the salesman order and GST billing workflow with recipe-based production, stock accounting, costing and monthly audit reports. The application uses React, FastAPI and a local SQLite database.”

### 0:35–1:05 — Roles and controls

**Show:** Login as Admin, then briefly show the Owner read-only view (Dashboard, Reports and Audit). Do not reveal passwords on screen.

**Say:** “The application separates operational access by role. Admin manages approvals and users; Salesman places orders; Storekeeper handles receipts and dispatch; Production Manager records BOM and production; Accountant handles invoices and collections. Owner access is read-only for overview, reports and audit.”

### 1:05–1:45 — Benchmark master data

**Show:** Murukku 200 g product, Retailer A (Tamil Nadu), Distributor B (Karnataka), flour/oil/spice materials, pouch/carton packaging and the BOM.

**Say:** “The benchmark starts with 100 kg flour at ₹42/kg, 30 litres of oil, 5 kg spice mix, 500 pouches, 30 cartons and 50 finished packets. One BOM batch expects 200 packets and defines 40 kg flour, 10 litres oil, 1.2 kg spice, 200 pouches and 10 cartons.”

### 1:45–2:25 — Purchase and GRN

**Show:** Create a purchase for 60 kg flour at ₹45/kg, approve it and create the GRN.

**Say:** “The purchase is entered once and received against a GRN. The stock ledger records the receipt. Moving weighted-average valuation updates the flour rate from ₹42 to ₹43.125 per kg.”

**Show:** Flour balance 160 kg and weighted-average rate ₹43.125/kg.

### 2:25–3:35 — Production and variance

**Show:** Create one production order for 200 packets. Record actual consumption: 40 kg flour, 10.5 litres oil, 1.2 kg spice, 194 pouches and 9 cartons. Record 188 good packets, ₹1,200 labour and ₹600 gas/power.

**Say:** “The production run compares actual consumption with the BOM. The six damaged pouches are still consumed packaging, so pouch consumption is 194. Actual good output is 188 packets.”

**Show:** Flour 120 kg, oil 19.5 L, spice 3.8 kg, pouches 306, cartons 21, yield variance −6%, oil variance +5%, finished stock 238 packets.

### 3:35–4:45 — Retailer A sales, GST invoice and dispatch

**Show:** Login as Salesman and place a 150-packet order for Retailer A. Submit it. Login as Admin and approve. Login as Accountant and generate the invoice.

**Say:** “The intra-state invoice uses the exercise's 5% GST rate. Taxable value is ₹7,500; CGST and SGST are ₹187.50 each; the invoice total is ₹7,875.”

**Show:** Login as Storekeeper and dispatch 150 packets. Show finished stock reducing from 238 to 88 packets.

### 4:45–5:35 — Distributor B shortage

**Show:** Salesman submits an order for 120 packets for Distributor B in Karnataka. Admin attempts approval.

**Say:** “Only 88 packets are available after Retailer A's dispatch. The system rejects approval with a structured stock-shortage response rather than allowing a negative stock balance.”

**Show:** Requested 120, available 88, shortage 32 packets. Explain that if a later, fulfilled inter-state invoice is generated, IGST is the applicable tax type in this exercise.

### 5:35–6:15 — Collection and outstanding

**Show:** Accountant records a ₹4,000 customer receipt against Retailer A's invoice.

**Say:** “The payment is linked to the invoice. The invoice and customer outstanding reduce to ₹3,875.”

### 6:15–7:05 — Costing and ledger traceability

**Show:** Production costing and inventory ledger entries.

**Say:** “The batch cost is ₹5,855: flour ₹1,725, oil ₹1,470, spice ₹240, pouches ₹485, cartons ₹135, labour ₹1,200 and gas/power ₹600. Dividing by 188 good packets gives approximately ₹31.14 per packet.”

**Show:** Purchase receipt, material issues, production output and dispatch references in the ledger.

### 7:05–7:45 — Reports, audit and close

**Show:** Sales/GST summary, inventory CSV export, production report/variance and audit trail. End on the dashboard.

**Say:** “The same transactions feed the stock ledger, production costing, receivables and reports. The main design principle is traceability: business events create linked records rather than silently overwriting stock. This completes the mandatory benchmark walkthrough.”

## Recording checklist

- [ ] Video duration is under 8 minutes.
- [ ] Both mobile-friendly Salesman view and Admin view are shown.
- [ ] The exact benchmark numbers are visible.
- [ ] Distributor B's 32-packet shortage is demonstrated.
- [ ] The ₹4,000 payment and ₹3,875 outstanding are shown.
- [ ] Cost per packet and ledger source references are shown.
- [ ] No real personal data, secrets or database paths are exposed.
- [ ] Upload as Unlisted and add the link to README/submission form.
