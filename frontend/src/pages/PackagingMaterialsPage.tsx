import React, { useEffect, useState } from 'react';
import { Plus } from 'lucide-react';
import { packagingApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { PackagingMaterial } from '../types';

export const PackagingMaterialsPage: React.FC = () => {
  const [items, setItems] = useState<PackagingMaterial[]>([]);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({ code: '', name: '', unit: 'Piece', purchase_cost: '5', min_stock: '100' });

  const load = () => packagingApi.list().then(setItems);
  useEffect(() => {
    load();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await packagingApi.create({
        ...form,
        purchase_cost: Number(form.purchase_cost),
        min_stock: Number(form.min_stock),
      });
      setOpen(false);
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Failed to save');
    }
  };

  const columns: Column<PackagingMaterial>[] = [
    { key: 'code', header: 'Code' },
    { key: 'name', header: 'Packaging Name' },
    { key: 'unit', header: 'Unit' },
    { key: 'purchase_cost', header: 'Cost (₹)', align: 'right', render: (r) => r.purchase_cost.toFixed(2) },
    { key: 'current_stock', header: 'Stock', align: 'right' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  return (
    <div>
      <PageHeader
        title="Packaging Materials"
        subtitle="Pouches, labels, and corrugated boxes"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Add Packaging
          </button>
        }
      />

      <DataTable data={items} columns={columns} searchKeys={['code', 'name']} />

      <Modal open={open} onClose={() => setOpen(false)} title="New Packaging Material">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Code *</label>
              <input required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" placeholder="PM-004" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Name *</label>
              <input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Unit</label>
              <input required value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Cost (₹)</label>
              <input type="number" step="0.01" required value={form.purchase_cost} onChange={(e) => setForm({ ...form, purchase_cost: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Min Stock</label>
              <input type="number" required value={form.min_stock} onChange={(e) => setForm({ ...form, min_stock: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Create</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
