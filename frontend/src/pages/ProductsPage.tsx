import React, { useEffect, useState } from 'react';
import { Plus } from 'lucide-react';
import { productsApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { Product } from '../types';

export const ProductsPage: React.FC = () => {
  const [products, setProducts] = useState<Product[]>([]);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({
    code: '',
    name: '',
    unit: 'Packet',
    selling_price: '120',
    hsn_code: '21069099',
    gst_rate: '12',
    min_stock: '25',
  });

  const load = () => productsApi.list().then(setProducts);
  useEffect(() => {
    load();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await productsApi.create({
        ...form,
        selling_price: Number(form.selling_price),
        gst_rate: Number(form.gst_rate),
        min_stock: Number(form.min_stock),
      });
      setOpen(false);
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Failed to save');
    }
  };

  const columns: Column<Product>[] = [
    { key: 'code', header: 'Code' },
    { key: 'name', header: 'Product Name' },
    { key: 'hsn_code', header: 'HSN' },
    { key: 'gst_rate', header: 'GST %', align: 'right', render: (r) => `${r.gst_rate}%` },
    { key: 'selling_price', header: 'Price (₹)', align: 'right', render: (r) => r.selling_price.toFixed(2) },
    {
      key: 'current_stock',
      header: 'Stock',
      align: 'right',
      render: (r) => (
        <span className={r.current_stock <= r.min_stock ? 'text-rose-600 font-semibold' : ''}>
          {r.current_stock} {r.unit}
        </span>
      ),
    },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  return (
    <div>
      <PageHeader
        title="Finished Products"
        subtitle="Packaged food SKUs, HSN codes, GST rates, and finished goods stock"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Add Product
          </button>
        }
      />

      <DataTable data={products} columns={columns} searchKeys={['code', 'name', 'hsn_code']} />

      <Modal open={open} onClose={() => setOpen(false)} title="New Finished Product">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Code *</label>
              <input required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" placeholder="FG-006" />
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
              <label className="block text-xs font-medium text-slate-700 mb-1">Selling Price (₹)</label>
              <input type="number" step="0.01" required value={form.selling_price} onChange={(e) => setForm({ ...form, selling_price: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">GST %</label>
              <input type="number" step="0.01" required value={form.gst_rate} onChange={(e) => setForm({ ...form, gst_rate: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">HSN Code</label>
              <input required value={form.hsn_code} onChange={(e) => setForm({ ...form, hsn_code: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Min Stock Alert</label>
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
