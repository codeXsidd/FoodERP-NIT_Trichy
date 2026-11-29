import React, { useEffect, useState } from 'react';
import { Plus } from 'lucide-react';
import { authApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { User, UserRole } from '../types';

export const UsersPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({
    username: '',
    email: '',
    full_name: '',
    password: '',
    role: 'SALESMAN' as UserRole,
  });

  const load = () => authApi.listUsers().then(setUsers);
  useEffect(() => {
    load();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await authApi.createUser(form);
      setOpen(false);
      setForm({ username: '', email: '', full_name: '', password: '', role: 'SALESMAN' });
      load();
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || 'Failed to create user');
    }
  };

  const columns: Column<User>[] = [
    { key: 'username', header: 'Username' },
    { key: 'full_name', header: 'Full Name' },
    { key: 'email', header: 'Email' },
    { key: 'role', header: 'Role' },
    { key: 'is_active', header: 'Status', render: (r) => <StatusBadge status={r.is_active ? 'ACTIVE' : 'INACTIVE'} /> },
  ];

  return (
    <div>
      <PageHeader
        title="User Accounts & Roles"
        subtitle="Manage role-based access control across ERP modules"
        action={
          <button type="button" onClick={() => setOpen(true)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Add User
          </button>
        }
      />

      <DataTable data={users} columns={columns} searchKeys={['username', 'full_name', 'role']} />

      <Modal open={open} onClose={() => setOpen(false)} title="Create User Account">
        {error && <div className="mb-3 p-2.5 text-xs bg-rose-50 text-rose-700 rounded-lg">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Username *</label>
              <input required value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Role *</label>
              <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value as UserRole })} className="w-full px-3 py-1.5 text-sm border rounded-lg">
                <option value="ADMIN">ADMIN</option>
                <option value="OWNER">OWNER</option>
                <option value="SALESMAN">SALESMAN</option>
                <option value="STOREKEEPER">STOREKEEPER</option>
                <option value="PRODUCTION_MANAGER">PRODUCTION_MANAGER</option>
                <option value="ACCOUNTANT">ACCOUNTANT</option>
                <option value="OWNER">OWNER (READ ONLY)</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Full Name *</label>
            <input required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Email *</label>
              <input type="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Password *</label>
              <input type="password" required minLength={6} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} className="w-full px-3 py-1.5 text-sm border rounded-lg" />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border rounded-lg">Cancel</button>
            <button type="submit" className="px-4 py-1.5 text-sm bg-indigo-600 text-white rounded-lg font-medium">Create User</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
