import React, { useEffect, useState } from 'react';
import { financeApi, productsApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { PageHeader } from '../components/ui/PageHeader';
import type { Product, ProductionCosting } from '../types';

export const CostingsPage: React.FC = () => {
  const [costings, setCostings] = useState<ProductionCosting[]>([]);
  const [products, setProducts] = useState<Product[]>([]);

  useEffect(() => {
    financeApi.listCostings().then(setCostings);
    productsApi.list().then(setProducts);
  }, []);

  const productName = (id: number) => products.find((p) => p.id === id)?.name || `Product #${id}`;

  const columns: Column<ProductionCosting>[] = [
    { key: 'batch_no', header: 'Batch No' },
    { key: 'product_id', header: 'Product', render: (r) => productName(r.product_id) },
    { key: 'units_produced', header: 'Units', align: 'right' },
    { key: 'raw_material_cost', header: 'RM Cost (₹)', align: 'right', render: (r) => r.raw_material_cost.toFixed(2) },
    { key: 'total_production_cost', header: 'Total Cost (₹)', align: 'right', render: (r) => r.total_production_cost.toFixed(2) },
    { key: 'cost_per_unit', header: 'Actual/Unit (₹)', align: 'right', render: (r) => r.cost_per_unit.toFixed(2) },
    { key: 'yield_variance_pct', header: 'Yield Variance', align: 'right', render: (r) => `${r.yield_variance_pct > 0 ? '+' : ''}${r.yield_variance_pct.toFixed(2)}%` },
    {
      key: 'consumption_variances',
      header: 'Material Variance',
      render: (r) => (
        <div className="space-y-0.5 text-xs">
          {Object.entries(r.consumption_variances || {}).map(([name, variance]) => (
            <div key={name}>
              {name.split(':').slice(1).join(':')}: {variance.variance_pct === null ? 'N/A' : `${variance.variance_pct > 0 ? '+' : ''}${variance.variance_pct.toFixed(2)}%`}
            </div>
          ))}
        </div>
      ),
    },
    { key: 'standard_cost_per_unit', header: 'Std/Unit (₹)', align: 'right', render: (r) => r.standard_cost_per_unit.toFixed(2) },
    {
      key: 'cost_variance',
      header: 'Variance (₹)',
      align: 'right',
      render: (r) => (
        <span className={r.cost_variance > 0 ? 'text-rose-600 font-semibold' : 'text-emerald-600 font-semibold'}>
          {r.cost_variance > 0 ? `+${r.cost_variance.toFixed(2)}` : r.cost_variance.toFixed(2)}
        </span>
      ),
    },
  ];

  return (
    <div>
      <PageHeader
        title="Production Costing & Variance"
        subtitle="Batch-level cost breakdown comparing actual unit cost against BOM standard cost"
      />
      <DataTable data={costings} columns={columns} searchKeys={['batch_no']} emptyMessage="Complete a production run to generate costing analysis." />
    </div>
  );
};
