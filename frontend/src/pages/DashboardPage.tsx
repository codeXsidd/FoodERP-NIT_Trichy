import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertTriangle, IndianRupee, PackageCheck, TrendingUp, Wallet } from 'lucide-react';
import { dashboardApi } from '../api/modules';
import { PageHeader } from '../components/ui/PageHeader';
import type { DashboardCharts, DashboardMetrics } from '../types';

const PIE_COLORS = ['#4f46e5', '#10b981', '#f59e0b'];

const formatINR = (n: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);

export const DashboardPage: React.FC = () => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [charts, setCharts] = useState<DashboardCharts | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([dashboardApi.metrics(), dashboardApi.charts()])
      .then(([m, c]) => {
        setMetrics(m);
        setCharts(c);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="p-8 text-sm text-slate-500">Loading executive metrics...</div>;
  }

  return (
    <div>
      <PageHeader
        title="Executive Dashboard"
        subtitle="Real-time Order-to-Audit metrics across Sales, Production, Inventory, and Finance"
      />

      {/* KPI Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500">
            <span>Total Sales Revenue</span>
            <IndianRupee className="w-4 h-4 text-indigo-600" />
          </div>
          <div className="text-2xl font-bold text-slate-900 mt-2">{formatINR(metrics?.total_sales ?? 0)}</div>
          <div className="text-xs text-slate-500 mt-1">
            30d: {formatINR(metrics?.monthly_sales ?? 0)}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500">
            <span>Customer Outstanding</span>
            <Wallet className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="text-2xl font-bold text-slate-900 mt-2">
            {formatINR(metrics?.customer_outstanding ?? 0)}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            Payables: {formatINR(metrics?.supplier_outstanding ?? 0)}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500">
            <span>Total Inventory Valuation</span>
            <PackageCheck className="w-4 h-4 text-blue-600" />
          </div>
          <div className="text-2xl font-bold text-slate-900 mt-2">
            {formatINR(metrics?.total_inventory_val ?? 0)}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            Produced: {metrics?.total_produced_qty ?? 0} units
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500">
            <span>Pending & Alerts</span>
            <AlertTriangle className="w-4 h-4 text-amber-600" />
          </div>
          <div className="text-2xl font-bold text-slate-900 mt-2">{metrics?.low_stock_count ?? 0} Low Stock</div>
          <div className="text-xs text-slate-500 mt-1">
            SO: {metrics?.pending_sales_orders ?? 0} • PO: {metrics?.pending_purchase_orders ?? 0} • Prod:{' '}
            {metrics?.pending_production_orders ?? 0}
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <div className="flex items-center gap-2 mb-4">
            <TrendingUp className="w-4 h-4 text-indigo-600" />
            <h2 className="text-sm font-semibold text-slate-900">6-Month Sales vs Purchases Trend</h2>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={charts?.monthly_trends ?? []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="sales" name="Sales (₹)" fill="#4f46e5" radius={[4, 4, 0, 0]} />
                <Bar dataKey="purchases" name="Purchases (₹)" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Inventory Value Distribution</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={charts?.inventory_distribution ?? []}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="45%"
                  outerRadius={80}
                  label
                >
                  {(charts?.inventory_distribution ?? []).map((_, idx) => (
                    <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
