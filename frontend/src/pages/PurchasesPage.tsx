import React, { useEffect, useState } from 'react';
import { CheckCircle, PackagePlus, Plus } from 'lucide-react';
import { purchaseApi, rawMaterialsApi, suppliersApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { GoodsReceipt, PurchaseOrder, RawMaterial, Supplier } from '../types';

export const PurchasesPage: React.FC = () => {
  const [orders, setOrders] = useState<PurchaseOrder[]>([]);
  const [grns, setGrns] = useState<GoodsReceipt[]>([]);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [rms, setRms] = useState<RawMaterial[]>([]);
  const [tab, setTab] = useState<'po' | 'grn'>('po');
  const [openCreate, setOpenCreate] = useState(false);
  const [grnPo, setGrnPo] = useState<PurchaseOrder | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [supplierId, setSupplierId] = useState('');
  const [rmId, setRmId] = useState('');
  const [qty, setQty] = useState('50');
  const [unitPrice, setUnitPrice] = useState('52');
  const [supInv, setSupInv] = useState('');

  const load = () => {
    purchaseApi.list().then(setOrders);
    purchaseApi.listGrns().then(setGrns);
  };

  useEffect(() => {
    load();
    suppliersApi.list().then(setSuppliers);
    rawMaterialsApi.list().then(setRms);
  }, []);

  const supName = (id: number) => suppliers.find((s) => s.id === id)?.name || `Supplier #${id}`;

  const handleCreatePO = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const rm = rms.find((r) => r.id === Number(rmId));
    if (!rm) return;
    try {
      await purchaseApi.create({
        supplier_id: Number(supplierId),
        items: [
          {
            item_type: 'raw_material',
            raw_material_id: rm.id,
            item_name: rm.name,
            quantity: Number(qty),
            unit: rm.base_unit,
            unit_price: Number(unitPrice),
            tax_rate: 5.0,
          },
        ],
      });
      setOpenCreate(false);
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Failed to create PO');
    }
  };

  const handleApprove = async (id: number) => {
    await purchaseApi.approve(id);
    load();
  };

  const handleCreateGRN = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!grnPo) return;
    setError(null);
    try {
      await purchaseApi.createGrn({
        po_id: grnPo.id,
        supplier_invoice_no: supInv,
        items: grnPo.items.map((it) => ({
          po_item_id: it.id,
          received_qty: it.quantity - it.received_quantity,
          accepted_qty: it.quantity - it.received_quantity,
          rejected_qty: 0,
        })),
      });
      setGrnPo(null);
      setSupInv('');
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'GRN failed');
    }
  };

  const poCols: Column<PurchaseOrder>[] = [
    { key: 'po_number', header: 'PO Number' },
    { key: 'supplier_id', header: 'Supplier', render: (r) => supName(r.supplier_id) },
    { key: 'order_date', header: 'Date', render: (r) => new Date(r.order_date).toLocaleDateString() },
    { key: 'total_amount', header: 'Total (₹)', align: 'right', render: (r) => r.total_amount.toFixed(2) },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) => (
        <div className="flex items-center gap-2">
          {r.status === 'DRAFT' && (
            <button type="button" onClick={() => handleApprove(r.id)} className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium rounded bg-emerald-50 text-emerald-700 hover:bg-emerald-100">
              <CheckCircle className="w-3.5 h-3.5" /> Approve
            </button>
          )}
          {r.status === 'APPROVED' && (
            <button type="button" onClick={() => setGrnPo(r)} className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium rounded bg-indigo-50 text-indigo-700 hover:bg-indigo-100">
              <PackagePlus className="w-3.5 h-3.5" /> Receive GRN
            </button>
          )}
        </div>
      ),
    },
  ];

  const grnCols: Column<GoodsReceipt>[] = [
    { key: 'grn_number', header: 'GRN Number' },
    { key: 'supplier_id', header: 'Supplier', render: (r) => supName(r.supplier_id) },
    { key: 'supplier_invoice_no', header: 'Supplier Inv' },
    { key: 'total_accepted_value', header: 'Accepted Value (₹)', align: 'right', render: (r) => r.total_accepted_value.toFixed(2) },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  return (
    <div>
      <PageHeader
        title="Raw Material Purchases & GRN"
        subtitle="Create Purchase Orders, approve procurement, and post Goods Receipt Notes to inventory"
        action={
          <button type="button" onClick={() => setOpenCreate(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> New Purchase Order
          </button>
        }
      />

      <div className="flex gap-2 mb-4">
        <button type="button" onClick={() => setTab('po')} className={`px-3.5 py-1.5 rounded-lg text-sm font-medium ${tab === 'po' ? 'bg-slate-900 text-white' : 'bg-white border text-slate-700'}`}>
          Purchase Orders ({orders.length})
        </button>
        <button type="button" onClick={() => setTab('grn')} className={`px-3.5 py-1.5 rounded-lg text-sm font-medium ${tab === 'grn' ? 'bg-slate-900 text-white' : 'bg-white border text-slate-700'}`}>
          Goods Receipts ({grns.length})
        </button>
      </div>

      {tab === 'po' ? (
        <DataTable data={orders} columns={poCols} searchKeys={['po_number', 'status']} />
      ) : (
        <DataTable data={grns} columns={grnCols} searchKeys={['grn_number', 'supplier_invoice_no']} />
      )}

      <Modal open={openCreate} onClose={() => setOpenCreate(false)} title="New Purchase Order">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleCreatePO} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Supplier *</label>
            <select required value={supplierId} onChange={(e) => setSupplierId(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg">
              <option value="">-- Select Supplier --</option>
              {suppliers.map((s) => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Raw Material *</label>
            <select
              required
              value={rmId}
              onChange={(e) => {
                setRmId(e.target.value);
                const found = rms.find((r) => r.id === Number(e.target.value));
                if (found) setUnitPrice(String(found.average_cost));
              }}
              className="w-full px-3 py-1.5 text-sm border rounded-lg"
            >
              <option value="">-- Select Material --</option>
              {rms.map((r) => (
                <option key={r.id} value={r.id}>{r.name} ({r.base_unit})</option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Quantity *</label>
              <input type="number" step="0.01" required value={qty} onChange={(e) => setQty(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Unit Price (₹) *</label>
              <input type="number" step="0.01" required value={unitPrice} onChange={(e) => setUnitPrice(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpenCreate(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Create PO</button>
          </div>
        </form>
      </Modal>

      <Modal open={!!grnPo} onClose={() => setGrnPo(null)} title={`Receive Goods (GRN) - ${grnPo?.po_number}`}>
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleCreateGRN} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Supplier Invoice No</label>
            <input value={supInv} onChange={(e) => setSupInv(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" placeholder="INV-SUP-101" />
          </div>
          <div className="p-3 rounded-lg bg-slate-50 border text-xs space-y-1">
            {grnPo?.items.map((it) => (
              <div key={it.id} className="flex justify-between">
                <span>{it.item_name}</span>
                <span className="font-semibold">{it.quantity - it.received_quantity} {it.unit}</span>
              </div>
            ))}
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setGrnPo(null)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-emerald-600 text-white rounded-lg font-medium">Post GRN to Stock</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
