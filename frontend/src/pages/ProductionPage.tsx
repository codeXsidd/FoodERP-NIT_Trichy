import React, { useEffect, useState } from 'react';
import { CheckSquare, Play, Plus } from 'lucide-react';
import { bomApi, productionApi, productsApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { BOM, Product, ProductionOrder } from '../types';

export const ProductionPage: React.FC = () => {
  const [orders, setOrders] = useState<ProductionOrder[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [boms, setBoms] = useState<BOM[]>([]);
  const [openCreate, setOpenCreate] = useState(false);
  const [completeOrder, setCompleteOrder] = useState<ProductionOrder | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [productId, setProductId] = useState('');
  const [bomId, setBomId] = useState('');
  const [plannedQty, setPlannedQty] = useState('20');

  const [actualOut, setActualOut] = useState('');
  const [wastageQty, setWastageQty] = useState('0.5');
  const [labourCost, setLabourCost] = useState('250');
  const [overheadCost, setOverheadCost] = useState('150');

  const load = () => productionApi.list().then(setOrders);
  useEffect(() => {
    load();
    productsApi.list().then(setProducts);
    bomApi.list().then(setBoms);
  }, []);

  const productName = (id: number) => products.find((p) => p.id === id)?.name || `Product #${id}`;

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await productionApi.create({
        product_id: Number(productId),
        bom_id: Number(bomId),
        planned_quantity: Number(plannedQty),
      });
      setOpenCreate(false);
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Failed to create production order');
    }
  };

  const handleStart = async (id: number) => {
    await productionApi.start(id);
    load();
  };

  const handleComplete = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!completeOrder) return;
    setError(null);
    try {
      await productionApi.complete(completeOrder.id, {
        actual_output_qty: Number(actualOut),
        rejected_qty: 0,
        wastage_qty: Number(wastageQty),
        direct_labour_cost: Number(labourCost),
        allocated_overhead_cost: Number(overheadCost),
        consumptions: completeOrder.consumptions.map((c) => ({
          item_type: c.item_type,
          item_id: c.item_id,
          actual_consumed_qty: c.planned_qty,
        })),
      });
      setCompleteOrder(null);
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Completion failed');
    }
  };

  const columns: Column<ProductionOrder>[] = [
    { key: 'order_number', header: 'Batch Order' },
    { key: 'product_id', header: 'Product', render: (r) => productName(r.product_id) },
    { key: 'planned_quantity', header: 'Planned', align: 'right' },
    { key: 'actual_output_qty', header: 'Actual Output', align: 'right' },
    { key: 'wastage_qty', header: 'Wastage', align: 'right' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) => (
        <div className="flex items-center gap-2">
          {r.status === 'PLANNED' && (
            <button type="button" onClick={() => handleStart(r.id)} className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium rounded bg-amber-50 text-amber-700 hover:bg-amber-100">
              <Play className="w-3.5 h-3.5" /> Start
            </button>
          )}
          {(r.status === 'PLANNED' || r.status === 'IN_PROGRESS') && (
            <button
              type="button"
              onClick={() => {
                setCompleteOrder(r);
                setActualOut(String(r.planned_quantity));
              }}
              className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium rounded bg-emerald-50 text-emerald-700 hover:bg-emerald-100"
            >
              <CheckSquare className="w-3.5 h-3.5" /> Complete Run
            </button>
          )}
        </div>
      ),
    },
  ];

  const matchingBoms = boms.filter((b) => b.product_id === Number(productId) && b.is_active);

  return (
    <div>
      <PageHeader
        title="Production Runs"
        subtitle="Plan manufacturing batches, issue materials, record output, wastage, and batch costing"
        action={
          <button type="button" onClick={() => setOpenCreate(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Plan Production
          </button>
        }
      />

      <DataTable data={orders} columns={columns} searchKeys={['order_number', 'status']} />

      <Modal open={openCreate} onClose={() => setOpenCreate(false)} title="Plan Production Order">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleCreate} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Product *</label>
            <select required value={productId} onChange={(e) => { setProductId(e.target.value); setBomId(''); }} className="w-full px-3 py-1.5 text-sm border rounded-lg">
              <option value="">-- Select Product --</option>
              {products.map((p) => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Active BOM *</label>
            <select required value={bomId} onChange={(e) => setBomId(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg">
              <option value="">-- Select BOM --</option>
              {matchingBoms.map((b) => (
                <option key={b.id} value={b.id}>{b.version} (Yield: {b.expected_yield})</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Planned Quantity *</label>
            <input type="number" step="0.1" required value={plannedQty} onChange={(e) => setPlannedQty(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpenCreate(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Create Batch</button>
          </div>
        </form>
      </Modal>

      <Modal open={!!completeOrder} onClose={() => setCompleteOrder(null)} title={`Complete Batch - ${completeOrder?.order_number}`}>
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleComplete} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Actual Output Qty *</label>
              <input type="number" step="0.1" required value={actualOut} onChange={(e) => setActualOut(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Wastage Qty</label>
              <input type="number" step="0.1" value={wastageQty} onChange={(e) => setWastageQty(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Direct Labour Cost (₹)</label>
              <input type="number" step="0.01" value={labourCost} onChange={(e) => setLabourCost(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Allocated Overhead (₹)</label>
              <input type="number" step="0.01" value={overheadCost} onChange={(e) => setOverheadCost(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div className="p-3 rounded-lg bg-slate-50 border text-xs space-y-1">
            <div className="font-semibold text-slate-700 mb-1">Planned Material Consumption:</div>
            {completeOrder?.consumptions.map((c) => (
              <div key={c.id} className="flex justify-between">
                <span>{c.item_name}</span>
                <span>{c.planned_qty} {c.unit}</span>
              </div>
            ))}
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCompleteOrder(null)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-emerald-600 text-white rounded-lg font-medium">Complete & Post Stock</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
