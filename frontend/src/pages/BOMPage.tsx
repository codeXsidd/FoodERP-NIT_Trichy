import React, { useEffect, useState } from 'react';
import { Plus, Trash2 } from 'lucide-react';
import { bomApi, packagingApi, productsApi, rawMaterialsApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { BOM, PackagingMaterial, Product, RawMaterial } from '../types';

export const BOMPage: React.FC = () => {
  const [boms, setBoms] = useState<BOM[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [rms, setRms] = useState<RawMaterial[]>([]);
  const [pms, setPms] = useState<PackagingMaterial[]>([]);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [productId, setProductId] = useState('');
  const [version, setVersion] = useState('v1.0');
  const [expectedYield, setExpectedYield] = useState('10');
  const [wastagePct, setWastagePct] = useState('2');
  const [items, setItems] = useState<{ item_type: 'raw_material' | 'packaging'; item_id: string; quantity: string; unit: string }[]>([
    { item_type: 'raw_material', item_id: '', quantity: '1', unit: 'Kg' },
  ]);

  const load = () => bomApi.list().then(setBoms);

  useEffect(() => {
    load();
    productsApi.list().then(setProducts);
    rawMaterialsApi.list().then(setRms);
    packagingApi.list().then(setPms);
  }, []);

  const productName = (id: number) => products.find((p) => p.id === id)?.name || `Product #${id}`;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await bomApi.create({
        product_id: Number(productId),
        version,
        expected_yield: Number(expectedYield),
        standard_wastage_pct: Number(wastagePct),
        is_active: true,
        items: items.map((it) => ({
          item_type: it.item_type,
          raw_material_id: it.item_type === 'raw_material' ? Number(it.item_id) : null,
          packaging_material_id: it.item_type === 'packaging' ? Number(it.item_id) : null,
          quantity: Number(it.quantity),
          unit: it.unit,
        })),
      });
      setOpen(false);
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Failed to create BOM');
    }
  };

  const columns: Column<BOM>[] = [
    { key: 'product_id', header: 'Product', render: (r) => productName(r.product_id) },
    { key: 'version', header: 'Version' },
    { key: 'expected_yield', header: 'Yield', align: 'right' },
    { key: 'standard_wastage_pct', header: 'Std Wastage %', align: 'right', render: (r) => `${r.standard_wastage_pct}%` },
    { key: 'standard_cost', header: 'Std Unit Cost (₹)', align: 'right', render: (r) => r.standard_cost.toFixed(2) },
    { key: 'items', header: 'Ingredients', align: 'center', render: (r) => r.items.length },
    { key: 'is_active', header: 'Status', render: (r) => <StatusBadge status={r.is_active ? 'ACTIVE' : 'INACTIVE'} /> },
  ];

  return (
    <div>
      <PageHeader
        title="Bill of Materials (BOM)"
        subtitle="Versioned recipes, standard yields, and ingredient cost benchmarks"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Create BOM
          </button>
        }
      />

      <DataTable data={boms} columns={columns} searchKeys={['version']} />

      <Modal open={open} onClose={() => setOpen(false)} title="Create Versioned BOM" maxWidth="max-w-2xl">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="sm:col-span-2">
              <label className="block text-xs font-medium text-slate-700 mb-1">Finished Product *</label>
              <select required value={productId} onChange={(e) => setProductId(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg">
                <option value="">-- Select Product --</option>
                {products.map((p) => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Version *</label>
              <input required value={version} onChange={(e) => setVersion(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Batch Yield *</label>
              <input type="number" step="0.1" required value={expectedYield} onChange={(e) => setExpectedYield(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Standard Wastage %</label>
            <input type="number" step="0.1" value={wastagePct} onChange={(e) => setWastagePct(e.target.value)} className="w-32 px-3 py-1.5 text-sm border rounded-lg" />
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-700 uppercase">Ingredients</span>
              <button
                type="button"
                onClick={() => setItems([...items, { item_type: 'raw_material', item_id: '', quantity: '1', unit: 'Kg' }])}
                className="text-xs text-indigo-600 font-medium hover:underline"
              >
                + Add Row
              </button>
            </div>
            {items.map((row, idx) => (
              <div key={idx} className="grid grid-cols-12 gap-2 items-center">
                <select
                  value={row.item_type}
                  onChange={(e) => {
                    const copy = [...items];
                    copy[idx].item_type = e.target.value as 'raw_material' | 'packaging';
                    copy[idx].item_id = '';
                    copy[idx].unit = e.target.value === 'raw_material' ? 'Kg' : 'Piece';
                    setItems(copy);
                  }}
                  className="col-span-3 px-2 py-1.5 text-xs border rounded-lg"
                >
                  <option value="raw_material">Raw Material</option>
                  <option value="packaging">Packaging</option>
                </select>
                <select
                  required
                  value={row.item_id}
                  onChange={(e) => {
                    const copy = [...items];
                    copy[idx].item_id = e.target.value;
                    setItems(copy);
                  }}
                  className="col-span-5 px-2 py-1.5 text-xs border rounded-lg"
                >
                  <option value="">-- Item --</option>
                  {(row.item_type === 'raw_material' ? rms : pms).map((m) => (
                    <option key={m.id} value={m.id}>{m.name}</option>
                  ))}
                </select>
                <input
                  type="number"
                  step="0.01"
                  required
                  value={row.quantity}
                  onChange={(e) => {
                    const copy = [...items];
                    copy[idx].quantity = e.target.value;
                    setItems(copy);
                  }}
                  className="col-span-2 px-2 py-1.5 text-xs border rounded-lg"
                  placeholder="Qty"
                />
                <input
                  required
                  value={row.unit}
                  onChange={(e) => {
                    const copy = [...items];
                    copy[idx].unit = e.target.value;
                    setItems(copy);
                  }}
                  className="col-span-1 px-2 py-1.5 text-xs border rounded-lg"
                />
                <button
                  type="button"
                  disabled={items.length === 1}
                  onClick={() => setItems(items.filter((_, i) => i !== idx))}
                  className="col-span-1 text-rose-500 disabled:opacity-30 flex justify-center"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Save BOM</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
