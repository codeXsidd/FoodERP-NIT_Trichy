import React, { useEffect, useState } from 'react';
import { Truck } from 'lucide-react';
import { customersApi, invoiceApi, productsApi, salesApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { Customer, Dispatch, Product, SalesOrder } from '../types';

export const DispatchesPage: React.FC = () => {
  const [dispatches, setDispatches] = useState<Dispatch[]>([]);
  const [orders, setOrders] = useState<SalesOrder[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [soId, setSoId] = useState('');
  const [transport, setTransport] = useState('');
  const [vehicleNo, setVehicleNo] = useState('');

  const load = () => {
    invoiceApi.listDispatches().then(setDispatches);
    salesApi.list().then(setOrders);
  };

  useEffect(() => {
    load();
    customersApi.list().then(setCustomers);
    productsApi.list().then(setProducts);
  }, []);

  const custName = (id: number) => customers.find((c) => c.id === id)?.name || `Customer #${id}`;
  const dispatchableOrders = orders.filter((o) => ['APPROVED', 'PARTIALLY_DISPATCHED'].includes(o.status));

  const handleDispatch = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const so = orders.find((o) => o.id === Number(soId));
    if (!so) return;

    const itemsToDispatch = so.items
      .filter((it) => it.quantity - it.dispatched_quantity > 0)
      .map((it) => ({
        product_id: it.product_id,
        quantity: it.quantity - it.dispatched_quantity,
        unit: products.find((p) => p.id === it.product_id)?.unit || 'Packet',
      }));

    try {
      await invoiceApi.createDispatch({
        sales_order_id: so.id,
        transport_name: transport,
        vehicle_no: vehicleNo,
        items: itemsToDispatch,
      });
      setOpen(false);
      setSoId('');
      setTransport('');
      setVehicleNo('');
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Dispatch failed');
    }
  };

  const columns: Column<Dispatch>[] = [
    { key: 'dispatch_number', header: 'Dispatch #' },
    { key: 'customer_id', header: 'Customer', render: (r) => custName(r.customer_id) },
    { key: 'dispatch_date', header: 'Date', render: (r) => new Date(r.dispatch_date).toLocaleDateString() },
    { key: 'transport_name', header: 'Transport' },
    { key: 'vehicle_no', header: 'Vehicle #' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  return (
    <div>
      <PageHeader
        title="Dispatches"
        subtitle="Dispatch approved orders and automatically deduct finished goods stock"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Truck className="w-4 h-4" /> Create Dispatch
          </button>
        }
      />

      <DataTable data={dispatches} columns={columns} searchKeys={['dispatch_number', 'transport_name', 'vehicle_no']} />

      <Modal open={open} onClose={() => setOpen(false)} title="Dispatch Approved Order">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleDispatch} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Sales Order *</label>
            <select required value={soId} onChange={(e) => setSoId(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg">
              <option value="">-- Select Order --</option>
              {dispatchableOrders.map((o) => (
                <option key={o.id} value={o.id}>
                  {o.order_number} - {custName(o.customer_id)}
                </option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Transport Name</label>
              <input value={transport} onChange={(e) => setTransport(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" placeholder="KPN Parcel" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Vehicle No</label>
              <input value={vehicleNo} onChange={(e) => setVehicleNo(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" placeholder="TN45AB1234" />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Confirm Dispatch</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
