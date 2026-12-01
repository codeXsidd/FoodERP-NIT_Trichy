import React, { useEffect, useState } from 'react';
import { CheckCircle, Plus, Send } from 'lucide-react';
import { customersApi, productsApi, salesApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { Customer, Product, SalesOrder, SalesOrderStockCheck } from '../types';
import { useAuth } from '../contexts/AuthContext';

export const SalesPage: React.FC = () => {
  const [orders, setOrders] = useState<SalesOrder[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [stockChecks, setStockChecks] = useState<Record<number, SalesOrderStockCheck>>({});
  const [stockCheckErrors, setStockCheckErrors] = useState<Record<number, string>>({});
  const { user } = useAuth();

  const [customerId, setCustomerId] = useState('');
  const [productId, setProductId] = useState('');
  const [qty, setQty] = useState('10');
  const [address, setAddress] = useState('');

  const load = () => salesApi.list().then(setOrders);
  useEffect(() => {
    load();
    customersApi.list().then(setCustomers);
    productsApi.list().then(setProducts);
  }, []);

  const custName = (id: number) => customers.find((c) => c.id === id)?.name || `Customer #${id}`;

  const handleStockCheck = async (orderId: number) => {
    setStockCheckErrors((current) => ({ ...current, [orderId]: '' }));
    try {
      const result = await salesApi.stockCheck(orderId);
      setStockChecks((current) => ({ ...current, [orderId]: result }));
    } catch (err: unknown) {
      const message =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        'Unable to check current stock';
      setStockCheckErrors((current) => ({ ...current, [orderId]: message }));
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const prod = products.find((p) => p.id === Number(productId));
    if (!prod) return;
    try {
      await salesApi.create({
        customer_id: Number(customerId),
        delivery_address: address,
        items: [
          {
            product_id: prod.id,
            quantity: Number(qty),
            unit_price: prod.selling_price,
            discount_pct: 0,
            tax_rate: prod.gst_rate,
          },
        ],
      });
      setOpen(false);
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Failed to create order');
    }
  };

  const columns: Column<SalesOrder>[] = [
    { key: 'order_number', header: 'Order #' },
    { key: 'customer_id', header: 'Customer', render: (r) => custName(r.customer_id) },
    { key: 'order_date', header: 'Date', render: (r) => new Date(r.order_date).toLocaleDateString() },
    { key: 'total_amount', header: 'Total (₹)', align: 'right', render: (r) => r.total_amount.toFixed(2) },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Workflow',
      render: (r) => (
        <div className="flex flex-wrap items-center gap-2">
          {r.status === 'DRAFT' && (
            <button type="button" onClick={() => salesApi.submit(r.id).then(load)} className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium rounded bg-indigo-50 text-indigo-700 hover:bg-indigo-100">
              <Send className="w-3 h-3" /> Submit
            </button>
          )}
          {user?.role === 'ADMIN' && (r.status === 'DRAFT' || r.status === 'PENDING_APPROVAL') && (
            <>
              <button
                type="button"
                onClick={() => handleStockCheck(r.id)}
                className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium rounded bg-amber-50 text-amber-800 hover:bg-amber-100"
              >
                Check Stock
              </button>
              <button type="button" onClick={() => salesApi.approve(r.id).then(load)} className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium rounded bg-emerald-50 text-emerald-700 hover:bg-emerald-100">
                <CheckCircle className="w-3 h-3" /> Approve
              </button>
            </>
          )}
          {stockCheckErrors[r.id] && (
            <span className="text-xs text-rose-600">{stockCheckErrors[r.id]}</span>
          )}
          {stockChecks[r.id] && (
            <div className={`basis-full mt-1 rounded-md px-2.5 py-2 text-xs ${stockChecks[r.id].sufficient ? 'bg-emerald-50 text-emerald-800' : 'bg-amber-50 text-amber-900'}`}>
              {stockChecks[r.id].items.map((item) => (
                <div key={item.product_id}>
                  {item.product_name}: requested {item.requested_quantity} {item.unit}, available {item.available_quantity} {item.unit}
                  {!item.sufficient && ` — shortage ${item.shortage_quantity} ${item.unit}`}
                </div>
              ))}
              <div className="font-semibold mt-1">
                {stockChecks[r.id].sufficient ? 'Stock is sufficient.' : 'Stock shortage detected. Review before approval.'}
              </div>
            </div>
          )}
        </div>
      ),
    },
  ];

  return (
    <div>
      <PageHeader
        title="Sales Orders"
        subtitle="Create customer orders, submit for verification, and approve for GST invoicing & dispatch"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> New Sales Order
          </button>
        }
      />

      <DataTable data={orders} columns={columns} searchKeys={['order_number', 'status']} />

      <Modal open={open} onClose={() => setOpen(false)} title="Create Sales Order">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleCreate} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Customer *</label>
            <select
              required
              value={customerId}
              onChange={(e) => {
                setCustomerId(e.target.value);
                const c = customers.find((cu) => cu.id === Number(e.target.value));
                if (c) setAddress(c.shipping_address || c.billing_address);
              }}
              className="w-full px-3 py-1.5 text-sm border rounded-lg"
            >
              <option value="">-- Select Customer --</option>
              {customers.map((c) => (
                <option key={c.id} value={c.id}>{c.name} ({c.state})</option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Product *</label>
              <select required value={productId} onChange={(e) => setProductId(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg">
                <option value="">-- Select Product --</option>
                {products.map((p) => (
                  <option key={p.id} value={p.id}>{p.name} (₹{p.selling_price})</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Quantity *</label>
              <input type="number" step="1" min="1" required value={qty} onChange={(e) => setQty(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Delivery Address *</label>
            <textarea required rows={2} value={address} onChange={(e) => setAddress(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Create Order</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
