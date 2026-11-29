import React, { useEffect, useState } from 'react';
import { Eye, Plus } from 'lucide-react';
import { customersApi, invoiceApi, salesApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { Customer, Invoice, SalesOrder } from '../types';

export const InvoicesPage: React.FC = () => {
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [orders, setOrders] = useState<SalesOrder[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [openGen, setOpenGen] = useState(false);
  const [viewInv, setViewInv] = useState<Invoice | null>(null);
  const [soId, setSoId] = useState('');
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    invoiceApi.list().then(setInvoices);
    salesApi.list().then(setOrders);
  };

  useEffect(() => {
    load();
    customersApi.list().then(setCustomers);
  }, []);

  const custName = (id: number) => customers.find((c) => c.id === id)?.name || `Customer #${id}`;
  const eligibleOrders = orders.filter((o) => ['APPROVED', 'PARTIALLY_DISPATCHED', 'DISPATCHED'].includes(o.status));

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await invoiceApi.generate(Number(soId));
      setOpenGen(false);
      setSoId('');
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Failed to generate invoice');
    }
  };

  const columns: Column<Invoice>[] = [
    { key: 'invoice_number', header: 'Invoice #' },
    { key: 'customer_id', header: 'Customer', render: (r) => custName(r.customer_id) },
    { key: 'place_of_supply', header: 'Place of Supply' },
    { key: 'taxable_amount', header: 'Taxable (₹)', align: 'right', render: (r) => r.taxable_amount.toFixed(2) },
    {
      key: 'tax',
      header: 'GST (₹)',
      align: 'right',
      render: (r) => (r.cgst_amount + r.sgst_amount + r.igst_amount).toFixed(2),
    },
    { key: 'total_amount', header: 'Total (₹)', align: 'right', render: (r) => r.total_amount.toFixed(2) },
    { key: 'outstanding_amount', header: 'Due (₹)', align: 'right', render: (r) => r.outstanding_amount.toFixed(2) },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'view',
      header: 'Details',
      render: (r) => (
        <button type="button" onClick={() => setViewInv(r)} className="inline-flex items-center gap-1 px-2 py-1 text-xs rounded bg-slate-100 hover:bg-slate-200 text-slate-700">
          <Eye className="w-3.5 h-3.5" /> View
        </button>
      ),
    },
  ];

  return (
    <div>
      <PageHeader
        title="GST Invoices"
        subtitle="Decimal-accurate CGST/SGST (Intra-state) and IGST (Inter-state) Tax Invoices"
        action={
          <button type="button" onClick={() => setOpenGen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Generate Invoice
          </button>
        }
      />

      <DataTable data={invoices} columns={columns} searchKeys={['invoice_number', 'place_of_supply', 'status']} />

      <Modal open={openGen} onClose={() => setOpenGen(false)} title="Generate GST Invoice from Approved Order">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleGenerate} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Approved Sales Order *</label>
            <select required value={soId} onChange={(e) => setSoId(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg">
              <option value="">-- Select Order --</option>
              {eligibleOrders.map((o) => (
                <option key={o.id} value={o.id}>
                  {o.order_number} - {custName(o.customer_id)} (₹{o.total_amount.toFixed(2)})
                </option>
              ))}
            </select>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpenGen(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Issue GST Invoice</button>
          </div>
        </form>
      </Modal>

      <Modal open={!!viewInv} onClose={() => setViewInv(null)} title={`Tax Invoice ${viewInv?.invoice_number}`} maxWidth="max-w-2xl">
        {viewInv && (
          <div className="space-y-4 text-sm">
            <div className="grid grid-cols-2 gap-3 p-3 bg-slate-50 rounded-lg border text-xs">
              <div><span className="text-slate-500">Customer:</span> <span className="font-semibold">{custName(viewInv.customer_id)}</span></div>
              <div><span className="text-slate-500">GSTIN:</span> {viewInv.customer_gstin || 'Unregistered'}</div>
              <div><span className="text-slate-500">Place of Supply:</span> {viewInv.place_of_supply}</div>
              <div><span className="text-slate-500">Tax Type:</span> {viewInv.is_interstate ? 'Inter-State (IGST)' : 'Intra-State (CGST + SGST)'}</div>
            </div>
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr className="border-b bg-slate-50 text-slate-600">
                  <th className="py-2 px-2 text-left">Item</th>
                  <th className="py-2 px-2 text-left">HSN</th>
                  <th className="py-2 px-2 text-right">Qty</th>
                  <th className="py-2 px-2 text-right">Rate</th>
                  <th className="py-2 px-2 text-right">GST %</th>
                  <th className="py-2 px-2 text-right">Total</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {viewInv.items.map((it) => (
                  <tr key={it.id}>
                    <td className="py-2 px-2">{it.item_name}</td>
                    <td className="py-2 px-2">{it.hsn_code}</td>
                    <td className="py-2 px-2 text-right">{it.quantity}</td>
                    <td className="py-2 px-2 text-right">₹{it.unit_price.toFixed(2)}</td>
                    <td className="py-2 px-2 text-right">{it.gst_rate}%</td>
                    <td className="py-2 px-2 text-right font-medium">₹{it.total_amount.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div className="border-t pt-3 text-xs space-y-1 text-right">
              <div>Taxable Value: ₹{viewInv.taxable_amount.toFixed(2)}</div>
              {viewInv.is_interstate ? (
                <div>IGST: ₹{viewInv.igst_amount.toFixed(2)}</div>
              ) : (
                <>
                  <div>CGST: ₹{viewInv.cgst_amount.toFixed(2)}</div>
                  <div>SGST: ₹{viewInv.sgst_amount.toFixed(2)}</div>
                </>
              )}
              <div className="text-base font-bold text-slate-900">Grand Total: ₹{viewInv.total_amount.toFixed(2)}</div>
              {viewInv.amount_in_words && <div className="text-slate-500 italic">{viewInv.amount_in_words}</div>}
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
};
