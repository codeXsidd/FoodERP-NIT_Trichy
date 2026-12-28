import React, { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  Activity,
  BarChart3,
  Box,
  Calculator,
  ClipboardList,
  CreditCard,
  Factory,
  FileSpreadsheet,
  FileText,
  Layers,
  LayoutDashboard,
  LogOut,
  Menu,
  Package,
  Receipt,
  ShieldCheck,
  ShoppingCart,
  Truck,
  UserCog,
  Users,
  Warehouse,
  X,
} from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import type { UserRole } from '../types';

interface NavItem {
  to: string;
  label: string;
  icon: React.ReactNode;
  roles?: UserRole[];
}

interface NavGroup {
  title: string;
  items: NavItem[];
}

const OPERATIONAL_ROLES: UserRole[] = [
  'ADMIN',
  'SALESMAN',
  'STOREKEEPER',
  'PRODUCTION_MANAGER',
  'ACCOUNTANT',
];

const NAV_GROUPS: NavGroup[] = [
  {
    title: 'Overview',
    items: [{ to: '/', label: 'Dashboard', icon: <LayoutDashboard className="w-4 h-4" /> }],
  },
  {
    title: 'Master Data',
    items: [
      { to: '/customers', label: 'Customers', icon: <Users className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/suppliers', label: 'Suppliers', icon: <Factory className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/products', label: 'Finished Products', icon: <Package className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/raw-materials', label: 'Raw Materials', icon: <Layers className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/packaging', label: 'Packaging', icon: <Box className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
    ],
  },
  {
    title: 'Production & Stock',
    items: [
      { to: '/inventory', label: 'Inventory Ledger', icon: <Warehouse className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/bom', label: 'Bill of Materials', icon: <ClipboardList className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/purchases', label: 'Purchases & GRN', icon: <ShoppingCart className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/production', label: 'Production Runs', icon: <Activity className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/costings', label: 'Batch Costings', icon: <Calculator className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
    ],
  },
  {
    title: 'Sales & Finance',
    items: [
      { to: '/sales', label: 'Sales Orders', icon: <FileText className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/invoices', label: 'GST Invoices', icon: <Receipt className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/dispatches', label: 'Dispatches', icon: <Truck className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/payments', label: 'Payments', icon: <CreditCard className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
      { to: '/expenses', label: 'Expenses', icon: <FileSpreadsheet className="w-4 h-4" />, roles: OPERATIONAL_ROLES },
    ],
  },
  {
    title: 'Governance & Audit',
    items: [
      { to: '/reports', label: 'Reports & CSV', icon: <BarChart3 className="w-4 h-4" /> },
      { to: '/audit', label: 'Audit Trail', icon: <ShieldCheck className="w-4 h-4" />, roles: ['ADMIN', 'ACCOUNTANT', 'OWNER'] },
      { to: '/users', label: 'User Accounts', icon: <UserCog className="w-4 h-4" />, roles: ['ADMIN'] },
    ],
  },
];

export const AppLayout: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen flex bg-slate-100">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-slate-900/50 z-30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Dark Navy Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-40 w-64 bg-slate-900 text-slate-200 flex flex-col transition-transform duration-200 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        <div className="px-5 py-4 border-b border-slate-800 flex items-center justify-between">
          <div>
            <div className="text-base font-bold text-white tracking-tight">FoodERP</div>
            <div className="text-[11px] text-slate-400">NIT Tiruchirappalli • Order-to-Audit</div>
          </div>
          <button
            type="button"
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden text-slate-400 hover:text-white"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-5">
          {NAV_GROUPS.map((group) => {
            const visibleItems = group.items.filter((item) => {
              if (user?.role === 'OWNER' && !['/', '/reports', '/audit'].includes(item.to)) return false;
              return !item.roles || (user && (user.role === 'ADMIN' || item.roles.includes(user.role)));
            });
            if (visibleItems.length === 0) return null;

            return (
              <div key={group.title}>
                <div className="px-3 mb-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                  {group.title}
                </div>
                <div className="space-y-0.5">
                  {visibleItems.map((item) => (
                    <NavLink
                      key={item.to}
                      to={item.to}
                      end={item.to === '/'}
                      onClick={() => setSidebarOpen(false)}
                      className={({ isActive }) =>
                        `flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                          isActive
                            ? 'bg-indigo-600 text-white'
                            : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                        }`
                      }
                    >
                      {item.icon}
                      <span>{item.label}</span>
                    </NavLink>
                  ))}
                </div>
              </div>
            );
          })}
        </nav>

        <div className="p-4 border-t border-slate-800 bg-slate-950/50">
          <div className="text-xs font-medium text-white truncate">{user?.full_name}</div>
          <div className="text-[11px] text-indigo-400 font-medium mt-0.5">{user?.role}</div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 bg-white border-b border-slate-200 px-4 lg:px-6 flex items-center justify-between sticky top-0 z-20">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-1.5 rounded-md text-slate-600 hover:bg-slate-100"
            >
              <Menu className="w-5 h-5" />
            </button>
            <span className="text-xs font-medium text-slate-500 hidden sm:inline">
              South Indian Packaged Food Manufacturing ERP
            </span>
          </div>

          <div className="flex items-center gap-4">
            <div className="text-right hidden sm:block">
              <div className="text-xs font-semibold text-slate-800">{user?.username}</div>
              <div className="text-[11px] text-slate-500">{user?.role}</div>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-slate-700 bg-slate-100 hover:bg-slate-200 transition-colors"
            >
              <LogOut className="w-3.5 h-3.5" />
              Sign Out
            </button>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 overflow-x-hidden">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
