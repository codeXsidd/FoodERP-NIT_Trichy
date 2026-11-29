import React, { useEffect, useState } from 'react';
import { Plus } from 'lucide-react';
import { customersApi, financeApi, invoiceApi, suppliersApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import type { Customer, Invoice, Payment, Supplier } from '../types';

export const PaymentsPage: React.FC = () => {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [paymentType, setPaymentType] = useState<'CUSTOMER_RECEIPT' | 'SUPPLIER_PAYMENT'>('CUSTOMER_RECEIPT');
  const [entityId, setEntityId] = useState('');
  const [invoiceId, setInvoiceId] = useState('');
  const [amount, setAmount] = useState('');
  const [mode, setMode] = useState('NEFT');
  const [refNo, setRefNo] = useState('');

  const load = () => {
    financeApi.listPayments().then(setPayments);
    invoiceApi.list().then(setInvoices);
  };

  useEffect(() => {
    load();
    customersApi.list().then(setCustomers);
    suppliersApi.list().then(setSuppliers);
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await financeApi.recordPayment({
        payment_type: paymentType,
        entity_id: Number(entityId),
        invoice_id: paymentType === 'CUSTOMER_RECEIPT' && invoiceId ? Number(invoiceId) : null,
        amount: Number(amount),
        payment_mode: mode,
        reference_no: refNo || undefined,
      });
      setOpen(false);
      setEntityId('');
      setInvoiceId('');
      setAmount('');
      setRefNo('');
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Payment failed');
    }
  };

  const columns: Column<Payment>[] = [
    { key: 'payment_number', header: 'Payment #' },
    { key: 'payment_type', header: 'Type', render: (r) => r.payment_type.replace('_', ' ') },
    { key: 'entity_name', header: 'Party' },
    { key: 'payment_mode', header: 'Mode' },
    { key: 'reference_no', header: 'Ref #' },
    { key: 'amount', header: 'Amount (₹)', align: 'right', render: (r) => r.amount.toFixed(2) },
    { key: 'payment_date', header: 'Date', render: (r) => new Date(r.payment_date).toLocaleDateString() },
  ];

  const openInvoices = invoices.filter((i) => i.customer_id === Number(entityId) && i.outstanding_amount > 0);

  return (
    <div>
      <PageHeader
        title="Payments & Receipts"
        subtitle="Record customer receipts (allocated to invoices) and supplier payouts"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Record Payment
          </button>
        }
      />

      <DataTable data={payments} columns={columns} searchKeys={['payment_number', 'entity_name', 'reference_no']} />

      <Modal open={open} onClose={() => setOpen(false)} title="Record Payment">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Payment Type</label>
            <select value={paymentType} onChange={(e) => { setPaymentType(e.target.value as 'CUSTOMER_RECEIPT' | 'SUPPLIER_PAYMENT'); setEntityId(''); }} className="w-full px-3 py-1.5 text-sm border rounded-lg">
              <option value="CUSTOMER_RECEIPT">Customer Receipt</option>
              <option value="SUPPLIER_PAYMENT">Supplier Payment</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              {paymentType === 'CUSTOMER_RECEIPT' ? 'Customer *' : 'Supplier *'}
            </label>
            <select required value={entityId} onChange={(e) => setEntityId(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg">
              <option value="">-- Select Party --</option>
              {(paymentType === 'CUSTOMER_RECEIPT' ? customers : suppliers).map((p) => (
                <option key={p.id} value={p.id}>{p.name} (Bal: ₹{p.current_balance.toFixed(2)})</option>
              ))}
            </select>
          </div>
          {paymentType === 'CUSTOMER_RECEIPT' && openInvoices.length > 0 && (
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Allocate to Invoice (Optional)</label>
              <select value={invoiceId} onChange={(e) => setInvoiceId(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg">
                <option value="">-- On Account --</option>
                {openInvoices.map((inv) => (
                  <option key={inv.id} value={inv.id}>
                    {inv.invoice_number} (Due: ₹{inv.outstanding_amount.toFixed(2)})
                  </option>
                ))}
              </select>
            </div>
          )}
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Amount (₹) *</label>
              <input type="number" step="0.01" min="0.01" required value={amount} onChange={(e) => setAmount(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Mode</label>
              <select value={mode} onChange={(e) => setMode(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg">
                <option value="NEFT">NEFT</option>
                <option value="UPI">UPI</option>
                <option value="CASH">CASH</option>
                <option value="CHEQUE">CHEQUE</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Reference No</label>
            <input value={refNo} onChange={(e) => setRefNo(e.target.value)} className="w-full px-3 py-1.5 text-sm border rounded-lg" placeholder="UTR / Cheque #" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Record</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
