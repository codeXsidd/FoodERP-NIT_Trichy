import React, { useEffect, useState } from 'react';
import { Plus } from 'lucide-react';
import { rawMaterialsApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { RawMaterial } from '../types';

export const RawMaterialsPage: React.FC = () => {
  const [items, setItems] = useState<RawMaterial[]>([]);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({
    code: '',
    name: '',
    category: 'Flour',
    purchase_unit: 'Kg',
    base_unit: 'Kg',
    average_cost: '50',
    min_stock: '20',
  });

  const load = () => rawMaterialsApi.list().then(setItems);
  useEffect(() => {
    load();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await rawMaterialsApi.create({
        ...form,
        unit_conversion_ratio: 1.0,
        average_cost: Number(form.average_cost),
        min_stock: Number(form.min_stock),
      });
      setOpen(false);
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Failed to save');
    }
  };

  const columns: Column<RawMaterial>[] = [
    { key: 'code', header: 'Code' },
    { key: 'name', header: 'Material Name' },
    { key: 'category', header: 'Category' },
    { key: 'average_cost', header: 'Avg Cost (₹)', align: 'right', render: (r) => r.average_cost.toFixed(2) },
    {
      key: 'current_stock',
      header: 'Stock',
      align: 'right',
      render: (r) => (
        <span className={r.current_stock <= r.min_stock ? 'text-rose-600 font-semibold' : ''}>
          {r.current_stock} {r.base_unit}
        </span>
      ),
    },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  return (
    <div>
      <PageHeader
        title="Raw Materials"
        subtitle="Ingredients, flours, oils, and spices for production"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Add Raw Material
          </button>
        }
      />

      <DataTable data={items} columns={columns} searchKeys={['code', 'name', 'category']} />

      <Modal open={open} onClose={() => setOpen(false)} title="New Raw Material">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Code *</label>
              <input required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" placeholder="RM-006" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Name *</label>
              <input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Category</label>
              <input required value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Base Unit</label>
              <input required value={form.base_unit} onChange={(e) => setForm({ ...form, base_unit: e.target.value, purchase_unit: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Avg Cost (₹)</label>
              <input type="number" step="0.01" required value={form.average_cost} onChange={(e) => setForm({ ...form, average_cost: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Min Stock Alert</label>
            <input type="number" required value={form.min_stock} onChange={(e) => setForm({ ...form, min_stock: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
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
