import apiClient from './client';
import type {
  AuditLog,
  BOM,
  Customer,
  DashboardCharts,
  DashboardMetrics,
  Dispatch,
  Expense,
  GoodsReceipt,
  GstSummary,
  InventoryLedgerEntry,
  Invoice,
  LowStockItem,
  PackagingMaterial,
  Payment,
  Product,
  ProductCategory,
  ProductionCosting,
  ProductionOrder,
  PurchaseOrder,
  RawMaterial,
  SalesOrder,
  SalesOrderStockCheck,
  StockValuationSummary,
  Supplier,
  TokenResponse,
  User,
} from '../types';

export const authApi = {
  login: (username: string, password: string) =>
    apiClient.post<TokenResponse>('/auth/login', { username, password }).then((r) => r.data),
  me: () => apiClient.get<User>('/auth/me').then((r) => r.data),
  listUsers: () => apiClient.get<User[]>('/auth/users').then((r) => r.data),
  createUser: (data: Record<string, unknown>) =>
    apiClient.post<User>('/auth/users', data).then((r) => r.data),
};

export const customersApi = {
  list: (search?: string) =>
    apiClient.get<Customer[]>('/customers', { params: search ? { search } : {} }).then((r) => r.data),
  create: (data: Partial<Customer>) =>
    apiClient.post<Customer>('/customers', data).then((r) => r.data),
  update: (id: number, data: Partial<Customer>) =>
    apiClient.put<Customer>(`/customers/${id}`, data).then((r) => r.data),
};

export const suppliersApi = {
  list: (search?: string) =>
    apiClient.get<Supplier[]>('/suppliers', { params: search ? { search } : {} }).then((r) => r.data),
  create: (data: Partial<Supplier>) =>
    apiClient.post<Supplier>('/suppliers', data).then((r) => r.data),
  update: (id: number, data: Partial<Supplier>) =>
    apiClient.put<Supplier>(`/suppliers/${id}`, data).then((r) => r.data),
};

export const productsApi = {
  list: (search?: string) =>
    apiClient.get<Product[]>('/products', { params: search ? { search } : {} }).then((r) => r.data),
  categories: () => apiClient.get<ProductCategory[]>('/products/categories').then((r) => r.data),
  create: (data: Partial<Product>) =>
    apiClient.post<Product>('/products', data).then((r) => r.data),
  update: (id: number, data: Partial<Product>) =>
    apiClient.put<Product>(`/products/${id}`, data).then((r) => r.data),
};

export const rawMaterialsApi = {
  list: (search?: string) =>
    apiClient.get<RawMaterial[]>('/raw-materials', { params: search ? { search } : {} }).then((r) => r.data),
  create: (data: Partial<RawMaterial>) =>
    apiClient.post<RawMaterial>('/raw-materials', data).then((r) => r.data),
  update: (id: number, data: Partial<RawMaterial>) =>
    apiClient.put<RawMaterial>(`/raw-materials/${id}`, data).then((r) => r.data),
};

export const packagingApi = {
  list: () => apiClient.get<PackagingMaterial[]>('/packaging-materials').then((r) => r.data),
  create: (data: Partial<PackagingMaterial>) =>
    apiClient.post<PackagingMaterial>('/packaging-materials', data).then((r) => r.data),
  update: (id: number, data: Partial<PackagingMaterial>) =>
    apiClient.put<PackagingMaterial>(`/packaging-materials/${id}`, data).then((r) => r.data),
};

export const inventoryApi = {
  ledger: (item_type?: string) =>
    apiClient.get<InventoryLedgerEntry[]>('/inventory/ledger', { params: item_type ? { item_type } : {} }).then((r) => r.data),
  valuation: () => apiClient.get<StockValuationSummary>('/inventory/valuation').then((r) => r.data),
  lowStock: () => apiClient.get<LowStockItem[]>('/inventory/low-stock').then((r) => r.data),
  adjust: (data: {
    item_type: string;
    item_id: number;
    adjustment_type: 'ADD' | 'DEDUCT';
    quantity: number;
    reason: string;
  }) => apiClient.post<InventoryLedgerEntry>('/inventory/adjust', data).then((r) => r.data),
};

export const bomApi = {
  list: () => apiClient.get<BOM[]>('/boms').then((r) => r.data),
  create: (data: Record<string, unknown>) =>
    apiClient.post<BOM>('/boms', data).then((r) => r.data),
};

export const purchaseApi = {
  list: () => apiClient.get<PurchaseOrder[]>('/purchases').then((r) => r.data),
  create: (data: Record<string, unknown>) =>
    apiClient.post<PurchaseOrder>('/purchases', data).then((r) => r.data),
  approve: (id: number) =>
    apiClient.post<PurchaseOrder>(`/purchases/${id}/approve`).then((r) => r.data),
  listGrns: () => apiClient.get<GoodsReceipt[]>('/purchases/grn').then((r) => r.data),
  createGrn: (data: Record<string, unknown>) =>
    apiClient.post<GoodsReceipt>('/purchases/grn', data).then((r) => r.data),
};

export const productionApi = {
  list: () => apiClient.get<ProductionOrder[]>('/productions').then((r) => r.data),
  create: (data: Record<string, unknown>) =>
    apiClient.post<ProductionOrder>('/productions', data).then((r) => r.data),
  start: (id: number) =>
    apiClient.post<ProductionOrder>(`/productions/${id}/start`).then((r) => r.data),
  complete: (id: number, data: Record<string, unknown>) =>
    apiClient.post<ProductionOrder>(`/productions/${id}/complete`, data).then((r) => r.data),
};

export const salesApi = {
  list: () => apiClient.get<SalesOrder[]>('/sales').then((r) => r.data),
  create: (data: Record<string, unknown>) =>
    apiClient.post<SalesOrder>('/sales', data).then((r) => r.data),
  submit: (id: number) =>
    apiClient.post<SalesOrder>(`/sales/${id}/submit`).then((r) => r.data),
  approve: (id: number) =>
    apiClient.post<SalesOrder>(`/sales/${id}/approve`).then((r) => r.data),
  stockCheck: (id: number) =>
    apiClient.get<SalesOrderStockCheck>(`/sales/${id}/stock-check`).then((r) => r.data),
};

export const invoiceApi = {
  list: () => apiClient.get<Invoice[]>('/invoices').then((r) => r.data),
  generate: (sales_order_id: number, notes?: string) =>
    apiClient.post<Invoice>('/invoices/generate', { sales_order_id, notes }).then((r) => r.data),
  listDispatches: () => apiClient.get<Dispatch[]>('/invoices/dispatches').then((r) => r.data),
  createDispatch: (data: Record<string, unknown>) =>
    apiClient.post<Dispatch>('/invoices/dispatches', data).then((r) => r.data),
};

export const financeApi = {
  listPayments: () => apiClient.get<Payment[]>('/payments').then((r) => r.data),
  recordPayment: (data: Record<string, unknown>) =>
    apiClient.post<Payment>('/payments', data).then((r) => r.data),
  listExpenses: () => apiClient.get<Expense[]>('/expenses').then((r) => r.data),
  createExpense: (data: Record<string, unknown>) =>
    apiClient.post<Expense>('/expenses', data).then((r) => r.data),
  listCostings: () => apiClient.get<ProductionCosting[]>('/costings').then((r) => r.data),
};

export const dashboardApi = {
  metrics: () => apiClient.get<DashboardMetrics>('/dashboard/metrics').then((r) => r.data),
  charts: () => apiClient.get<DashboardCharts>('/dashboard/charts').then((r) => r.data),
};

export const reportsApi = {
  gstSummary: () => apiClient.get<GstSummary>('/reports/gst-summary').then((r) => r.data),
  downloadSalesCsv: () =>
    apiClient.get('/reports/sales/csv', { responseType: 'blob' }).then((r) => r.data),
  downloadPurchasesCsv: () =>
    apiClient.get('/reports/purchases/csv', { responseType: 'blob' }).then((r) => r.data),
  downloadStockSummaryCsv: () =>
    apiClient.get('/reports/stock-summary/csv', { responseType: 'blob' }).then((r) => r.data),
  downloadInventoryCsv: () =>
    apiClient.get('/reports/inventory/csv', { responseType: 'blob' }).then((r) => r.data),
  downloadProductionVarianceCsv: () =>
    apiClient.get('/reports/production-variance/csv', { responseType: 'blob' }).then((r) => r.data),
  downloadCollectionsCsv: () =>
    apiClient.get('/reports/collections/csv', { responseType: 'blob' }).then((r) => r.data),
  downloadOutstandingCsv: () =>
    apiClient.get('/reports/outstanding/csv', { responseType: 'blob' }).then((r) => r.data),
  downloadAuditSummaryPdf: () =>
    apiClient.get('/reports/audit-summary/pdf', { responseType: 'blob' }).then((r) => r.data),
};

export const auditApi = {
  list: (module?: string) =>
    apiClient.get<AuditLog[]>('/audit', { params: module ? { module } : {} }).then((r) => r.data),
};
