export type UserRole =
  | 'ADMIN'
  | 'OWNER'
  | 'SALESMAN'
  | 'STOREKEEPER'
  | 'PRODUCTION_MANAGER'
  | 'ACCOUNTANT'
  | 'OWNER';

export interface User {
  id: number;
  username: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  role: UserRole;
  username: string;
  full_name: string;
}

export interface Customer {
  id: number;
  code: string;
  name: string;
  contact_person?: string;
  phone: string;
  email?: string;
  billing_address: string;
  shipping_address?: string;
  gstin?: string;
  state: string;
  credit_limit: number;
  opening_balance: number;
  current_balance: number;
  status: string;
}

export interface Supplier {
  id: number;
  code: string;
  name: string;
  contact_person?: string;
  phone: string;
  email?: string;
  address: string;
  gstin?: string;
  payment_terms?: string;
  opening_balance: number;
  current_balance: number;
  status: string;
}

export interface ProductCategory {
  id: number;
  code: string;
  name: string;
  description?: string;
}

export interface Product {
  id: number;
  code: string;
  name: string;
  category_id?: number;
  description?: string;
  sku?: string;
  unit: string;
  selling_price: number;
  hsn_code: string;
  gst_rate: number;
  min_stock: number;
  current_stock: number;
  status: string;
}

export interface RawMaterial {
  id: number;
  code: string;
  name: string;
  category: string;
  purchase_unit: string;
  base_unit: string;
  unit_conversion_ratio: number;
  average_cost: number;
  min_stock: number;
  current_stock: number;
  supplier_id?: number;
  status: string;
}

export interface PackagingMaterial {
  id: number;
  code: string;
  name: string;
  unit: string;
  purchase_cost: number;
  min_stock: number;
  current_stock: number;
  status: string;
}

export interface InventoryLedgerEntry {
  id: number;
  transaction_date: string;
  item_type: string;
  item_id: number;
  item_code: string;
  item_name: string;
  transaction_type: string;
  reference_document?: string;
  quantity_in: number;
  quantity_out: number;
  balance_after: number;
  unit: string;
  unit_cost: number;
  total_value: number;
  created_by: string;
  notes?: string;
}

export interface StockValuationSummary {
  raw_materials_value: number;
  packaging_materials_value: number;
  finished_goods_value: number;
  total_inventory_value: number;
  low_stock_count: number;
}

export interface LowStockItem {
  type: string;
  id: number;
  code: string;
  name: string;
  current_stock: number;
  min_stock: number;
  unit: string;
}

export interface BOMItem {
  id?: number;
  item_type: 'raw_material' | 'packaging';
  raw_material_id?: number | null;
  packaging_material_id?: number | null;
  quantity: number;
  unit: string;
  standard_cost?: number;
}

export interface BOM {
  id: number;
  product_id: number;
  version: string;
  effective_date: string;
  expected_yield: number;
  standard_wastage_pct: number;
  standard_cost: number;
  is_active: boolean;
  notes?: string;
  items: BOMItem[];
}

export interface PurchaseItem {
  id: number;
  item_type: string;
  raw_material_id?: number;
  packaging_material_id?: number;
  item_name: string;
  quantity: number;
  received_quantity: number;
  unit: string;
  unit_price: number;
  tax_rate: number;
  tax_amount: number;
  total_amount: number;
}

export interface PurchaseOrder {
  id: number;
  po_number: string;
  supplier_id: number;
  order_date: string;
  status: string;
  subtotal: number;
  tax_amount: number;
  total_amount: number;
  notes?: string;
  created_by: string;
  approved_by?: string;
  items: PurchaseItem[];
}

export interface GoodsReceipt {
  id: number;
  grn_number: string;
  po_id: number;
  supplier_id: number;
  receipt_date: string;
  supplier_invoice_no?: string;
  vehicle_no?: string;
  status: string;
  total_accepted_value: number;
  created_by: string;
}

export interface ProductionConsumption {
  id: number;
  item_type: string;
  item_id: number;
  item_name: string;
  planned_qty: number;
  actual_consumed_qty: number;
  unit: string;
  unit_cost: number;
  total_cost: number;
}

export interface ProductionOrder {
  id: number;
  order_number: string;
  product_id: number;
  bom_id: number;
  planned_quantity: number;
  start_date: string;
  status: string;
  actual_output_qty: number;
  rejected_qty: number;
  wastage_qty: number;
  created_by: string;
  completed_at?: string;
  notes?: string;
  consumptions: ProductionConsumption[];
}

export interface SalesOrderItem {
  id: number;
  product_id: number;
  quantity: number;
  dispatched_quantity: number;
  unit_price: number;
  discount_pct: number;
  tax_rate: number;
  tax_amount: number;
  total_amount: number;
}

export interface SalesOrderStockCheckItem {
  product_id: number;
  product_name: string;
  requested_quantity: number;
  available_quantity: number;
  shortage_quantity: number;
  sufficient: boolean;
  unit: string;
}

export interface SalesOrderStockCheck {
  order_id: number;
  sufficient: boolean;
  items: SalesOrderStockCheckItem[];
}

export interface SalesOrder {
  id: number;
  order_number: string;
  customer_id: number;
  salesman_id: number;
  order_date: string;
  delivery_address: string;
  status: string;
  subtotal: number;
  discount_amount: number;
  tax_amount: number;
  total_amount: number;
  notes?: string;
  created_by: string;
  approved_by?: string;
  items: SalesOrderItem[];
}

export interface InvoiceItem {
  id: number;
  product_id: number;
  item_name: string;
  hsn_code: string;
  quantity: number;
  unit_price: number;
  discount_amount: number;
  taxable_value: number;
  gst_rate: number;
  cgst_amount: number;
  sgst_amount: number;
  igst_amount: number;
  total_amount: number;
}

export interface Invoice {
  id: number;
  invoice_number: string;
  sales_order_id?: number;
  customer_id: number;
  invoice_date: string;
  status: string;
  customer_gstin?: string;
  place_of_supply: string;
  is_interstate: boolean;
  taxable_amount: number;
  cgst_amount: number;
  sgst_amount: number;
  igst_amount: number;
  total_amount: number;
  amount_in_words?: string;
  paid_amount: number;
  outstanding_amount: number;
  created_by: string;
  items: InvoiceItem[];
}

export interface Dispatch {
  id: number;
  dispatch_number: string;
  sales_order_id: number;
  invoice_id?: number;
  customer_id: number;
  dispatch_date: string;
  transport_name?: string;
  vehicle_no?: string;
  tracking_no?: string;
  status: string;
  created_by: string;
}

export interface Payment {
  id: number;
  payment_number: string;
  payment_type: 'CUSTOMER_RECEIPT' | 'SUPPLIER_PAYMENT';
  entity_id: number;
  entity_name: string;
  invoice_id?: number;
  po_id?: number;
  payment_date: string;
  amount: number;
  payment_mode: string;
  reference_no?: string;
  notes?: string;
  created_by: string;
}

export interface Expense {
  id: number;
  expense_number: string;
  category: string;
  description: string;
  amount: number;
  expense_date: string;
  payment_mode: string;
  reference_no?: string;
  created_by: string;
}

export interface ProductionCosting {
  id: number;
  production_order_id: number;
  product_id: number;
  batch_no: string;
  units_produced: number;
  raw_material_cost: number;
  packaging_cost: number;
  direct_labour_cost: number;
  allocated_overhead_cost: number;
  total_production_cost: number;
  cost_per_unit: number;
  standard_cost_per_unit: number;
  cost_variance: number;
  material_variance: number;
  wastage_variance: number;
  yield_variance_pct: number;
  consumption_variances: Record<string, { planned_quantity: number; actual_quantity: number; variance_pct: number | null }>;
  created_at: string;
}

export interface AuditLog {
  id: number;
  timestamp: string;
  username: string;
  action: string;
  module: string;
  entity_type: string;
  entity_id?: number;
  notes?: string;
}

export interface DashboardMetrics {
  total_sales: number;
  monthly_sales: number;
  total_purchases: number;
  total_expenses: number;
  customer_outstanding: number;
  supplier_outstanding: number;
  total_produced_qty: number;
  total_wastage_qty: number;
  raw_material_stock_val: number;
  finished_goods_stock_val: number;
  packaging_stock_val: number;
  total_inventory_val: number;
  low_stock_count: number;
  pending_sales_orders: number;
  pending_purchase_orders: number;
  pending_production_orders: number;
}

export interface DashboardCharts {
  monthly_trends: { month: string; sales: number; purchases: number }[];
  inventory_distribution: { name: string; value: number }[];
}

export interface GstSummary {
  invoice_count: number;
  total_taxable_value: number;
  total_cgst: number;
  total_sgst: number;
  total_igst: number;
  total_tax_collected: number;
  grand_total: number;
}

export interface HealthResponse {
  status: string;
  service?: string;
  database?: string;
}

export type ConnectionStatus = 'checking' | 'connected' | 'disconnected';

export interface BackendHealthResponse {
  status: string;
  service: string;
}

export interface DbHealthResponse {
  status: string;
  database: string;
  message?: string;
}

export interface SystemHealth {
  backend: {
    status: ConnectionStatus;
    service?: string;
    message?: string;
    lastChecked: Date | null;
  };
  database: {
    status: ConnectionStatus;
    message?: string;
    lastChecked: Date | null;
  };
}
