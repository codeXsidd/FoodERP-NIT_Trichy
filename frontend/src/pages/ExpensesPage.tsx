import React, { useEffect, useState } from 'react';
import { Plus } from 'lucide-react';
import { financeApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import type { Expense } from '../types';

export const ExpensesPage: React.FC = () => {
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ category: 'Utilities', description: '', amount: '', payment_mode: 'BANK_TRANSFER' });

  const load = () => financeApi.listExpenses().then(setExpenses);
  useEffect(() => {
    load();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await financeApi.createExpense({
      ...form,
      amount: Number(form.amount),
    });
    setOpen(false);
    setForm({ category: 'Utilities', description: '', amount: '', payment_mode: 'BANK_TRANSFER' });
    load();
  };

  const columns: Column<Expense>[] = [
    { key: 'expense_number', header: 'Expense #' },
    { key: 'category', header: 'Category' },
    { key: 'description', header: 'Description' },
    { key: 'payment_mode', header: 'Mode' },
    { key: 'amount', header: 'Amount (₹)', align: 'right', render: (r) => r.amount.toFixed(2) },
    { key: 'expense_date', header: 'Date', render: (r) => new Date(r.expense_date).toLocaleDateString() },
  ];

  return (
    <div>
      <PageHeader
        title="Factory Expenses"
        subtitle="Track electricity, fuel, maintenance, and factory overheads"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Record Expense
          </button>
        }
      />

      <DataTable data={expenses} columns={columns} searchKeys={['expense_number', 'category', 'description']} />

      <Modal open={open} onClose={() => setOpen(false)} title="Record Factory Expense">
        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Category</label>
            <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg">
              <option value="Utilities">Utilities / Electricity</option>
              <option value="Fuel">Gas & Fuel</option>
              <option value="Maintenance">Machinery Maintenance</option>
              <option value="Transport">Freight & Logistics</option>
              <option value="Other">Other</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Description *</label>
            <input required value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Amount (₹) *</label>
              <input type="number" step="0.01" min="1" required value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Mode</label>
              <select value={form.payment_mode} onChange={(e) => setForm({ ...form, payment_mode: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg">
                <option value="BANK_TRANSFER">Bank Transfer</option>
                <option value="UPI">UPI</option>
                <option value="CASH">Cash</option>
              </select>
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Save</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
