import React, { useEffect, useState } from 'react';
import { AlertTriangle, ArrowUpDown } from 'lucide-react';
import { inventoryApi, packagingApi, productsApi, rawMaterialsApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import type {
  InventoryLedgerEntry,
  LowStockItem,
  PackagingMaterial,
  Product,
  RawMaterial,
  StockValuationSummary,
} from '../types';

export const InventoryPage: React.FC = () => {
  const [ledger, setLedger] = useState<InventoryLedgerEntry[]>([]);
  const [valuation, setValuation] = useState<StockValuationSummary | null>(null);
  const [lowStock, setLowStock] = useState<LowStockItem[]>([]);
  const [tab, setTab] = useState<'ledger' | 'low'>('ledger');
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [rms, setRms] = useState<RawMaterial[]>([]);
  const [pms, setPms] = useState<PackagingMaterial[]>([]);
  const [fgs, setFgs] = useState<Product[]>([]);

  const [form, setForm] = useState({
    item_type: 'raw_material',
    item_id: '',
    adjustment_type: 'ADD' as 'ADD' | 'DEDUCT',
    quantity: '',
    reason: '',
  });

  const load = () => {
    inventoryApi.ledger().then(setLedger);
    inventoryApi.valuation().then(setValuation);
    inventoryApi.lowStock().then(setLowStock);
  };

  useEffect(() => {
    load();
    rawMaterialsApi.list().then(setRms);
    packagingApi.list().then(setPms);
    productsApi.list().then(setFgs);
  }, []);

  const currentOptions =
    form.item_type === 'raw_material'
      ? rms.map((r) => ({ id: r.id, label: `${r.code} - ${r.name} (${r.current_stock} ${r.base_unit})` }))
      : form.item_type === 'packaging'
      ? pms.map((p) => ({ id: p.id, label: `${p.code} - ${p.name} (${p.current_stock} ${p.unit})` }))
      : fgs.map((f) => ({ id: f.id, label: `${f.code} - ${f.name} (${f.current_stock} ${f.unit})` }));

  const handleAdjust = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await inventoryApi.adjust({
        item_type: form.item_type,
        item_id: Number(form.item_id),
        adjustment_type: form.adjustment_type,
        quantity: Number(form.quantity),
        reason: form.reason,
      });
      setOpen(false);
      setForm({ item_type: 'raw_material', item_id: '', adjustment_type: 'ADD', quantity: '', reason: '' });
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Adjustment failed');
    }
  };

  const ledgerCols: Column<InventoryLedgerEntry>[] = [
    { key: 'transaction_date', header: 'Date', render: (r) => new Date(r.transaction_date).toLocaleString() },
    { key: 'item_code', header: 'Code' },
    { key: 'item_name', header: 'Item' },
    { key: 'transaction_type', header: 'Txn Type' },
    { key: 'reference_document', header: 'Reference' },
    { key: 'quantity_in', header: 'In', align: 'right', render: (r) => (r.quantity_in > 0 ? `+${r.quantity_in}` : '—') },
    { key: 'quantity_out', header: 'Out', align: 'right', render: (r) => (r.quantity_out > 0 ? `-${r.quantity_out}` : '—') },
    { key: 'balance_after', header: 'Balance', align: 'right', render: (r) => `${r.balance_after} ${r.unit}` },
    { key: 'created_by', header: 'By' },
  ];

  const lowCols: Column<LowStockItem>[] = [
    { key: 'type', header: 'Category' },
    { key: 'code', header: 'Code' },
    { key: 'name', header: 'Item Name' },
    { key: 'current_stock', header: 'Current', align: 'right', render: (r) => <span className="text-rose-600 font-semibold">{r.current_stock} {r.unit}</span> },
    { key: 'min_stock', header: 'Min Threshold', align: 'right', render: (r) => `${r.min_stock} ${r.unit}` },
  ];

  return (
    <div>
      <PageHeader
        title="Inventory Ledger & Valuation"
        subtitle="Immutable transaction-based stock movements and real-time valuation"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <ArrowUpDown className="w-4 h-4" /> Stock Adjustment
          </button>
        }
      />

      {valuation && (
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 mb-6">
          <div className="bg-white rounded-xl border p-4">
            <div className="text-xs text-slate-500">Raw Materials Value</div>
            <div className="text-lg font-bold text-slate-900 mt-1">₹{valuation.raw_materials_value.toLocaleString('en-IN')}</div>
          </div>
          <div className="bg-white rounded-xl border p-4">
            <div className="text-xs text-slate-500">Packaging Value</div>
            <div className="text-lg font-bold text-slate-900 mt-1">₹{valuation.packaging_materials_value.toLocaleString('en-IN')}</div>
          </div>
          <div className="bg-white rounded-xl border p-4">
            <div className="text-xs text-slate-500">Finished Goods Value</div>
            <div className="text-lg font-bold text-slate-900 mt-1">₹{valuation.finished_goods_value.toLocaleString('en-IN')}</div>
          </div>
          <div className="bg-white rounded-xl border p-4">
            <div className="text-xs text-slate-500">Total Inventory Value</div>
            <div className="text-lg font-bold text-indigo-700 mt-1">₹{valuation.total_inventory_value.toLocaleString('en-IN')}</div>
          </div>
        </div>
      )}

      <div className="flex gap-2 mb-4">
        <button type="button" onClick={() => setTab('ledger')} className={`px-3.5 py-1.5 rounded-lg text-sm font-medium ${tab === 'ledger' ? 'bg-slate-900 text-white' : 'bg-white border text-slate-700'}`}>
          Stock Ledger ({ledger.length})
        </button>
        <button type="button" onClick={() => setTab('low')} className={`inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-sm font-medium ${tab === 'low' ? 'bg-rose-600 text-white' : 'bg-white border text-slate-700'}`}>
          <AlertTriangle className="w-3.5 h-3.5" /> Low Stock Alerts ({lowStock.length})
        </button>
      </div>

      {tab === 'ledger' ? (
        <DataTable data={ledger} columns={ledgerCols} searchKeys={['item_code', 'item_name', 'transaction_type', 'reference_document']} />
      ) : (
        <DataTable data={lowStock} columns={lowCols} searchKeys={['code', 'name', 'type']} emptyMessage="All items are above minimum stock levels." />
      )}

      <Modal open={open} onClose={() => setOpen(false)} title="Manual Stock Adjustment">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleAdjust} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Item Category</label>
              <select value={form.item_type} onChange={(e) => setForm({ ...form, item_type: e.target.value, item_id: '' })} className="w-full px-3 py-1.5 text-sm border rounded-lg">
                <option value="raw_material">Raw Material</option>
                <option value="packaging">Packaging Material</option>
                <option value="finished_good">Finished Good</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Type</label>
              <select value={form.adjustment_type} onChange={(e) => setForm({ ...form, adjustment_type: e.target.value as 'ADD' | 'DEDUCT' })} className="w-full px-3 py-1.5 text-sm border rounded-lg">
                <option value="ADD">ADD (+)</option>
                <option value="DEDUCT">DEDUCT (-)</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Select Item *</label>
            <select required value={form.item_id} onChange={(e) => setForm({ ...form, item_id: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg">
              <option value="">-- Choose Item --</option>
              {currentOptions.map((o) => (
                <option key={o.id} value={o.id}>{o.label}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Quantity *</label>
            <input type="number" step="0.01" min="0.01" required value={form.quantity} onChange={(e) => setForm({ ...form, quantity: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Audit Reason *</label>
            <input required minLength={3} value={form.reason} onChange={(e) => setForm({ ...form, reason: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" placeholder="Physical stock audit reconciliation" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Post Adjustment</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
