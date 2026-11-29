import React, { useEffect, useState } from 'react';
import { Download, FileSpreadsheet, FileText } from 'lucide-react';
import { reportsApi } from '../api/modules';
import { PageHeader } from '../components/ui/PageHeader';
import type { GstSummary } from '../types';

export const ReportsPage: React.FC = () => {
  const [gst, setGst] = useState<GstSummary | null>(null);

  useEffect(() => {
    reportsApi.gstSummary().then(setGst);
  }, []);

  const downloadBlob = (blob: Blob, filename: string) => {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const csvExports = [
    { label: 'Sales & GST Register', desc: 'Invoices with CGST, SGST, IGST & dues', file: 'sales_register.csv', fn: reportsApi.downloadSalesCsv },
    { label: 'Purchase Register', desc: 'Supplier POs, tax, and procurement status', file: 'purchase_register.csv', fn: reportsApi.downloadPurchasesCsv },
    { label: 'Stock Summary', desc: 'Current balances and weighted-avg values', file: 'stock_summary.csv', fn: reportsApi.downloadStockSummaryCsv },
    { label: 'Immutable Stock Ledger', desc: 'Every stock IN/OUT ledger transaction', file: 'inventory_ledger.csv', fn: reportsApi.downloadInventoryCsv },
    { label: 'Production Variance & Cost/Packet', desc: 'Batch costs, unit cost & BOM variance', file: 'production_variance.csv', fn: reportsApi.downloadProductionVarianceCsv },
    { label: 'Collections Register', desc: 'Customer receipts & supplier payouts', file: 'collections_register.csv', fn: reportsApi.downloadCollectionsCsv },
    { label: 'Outstanding Balances', desc: 'Customer receivables & supplier payables', file: 'outstanding_balances.csv', fn: reportsApi.downloadOutstandingCsv },
  ];

  return (
    <div>
      <PageHeader
        title="Financial & Audit Reports"
        subtitle="GST reconciliation summary, CSV registers, and executive PDF audit export"
        action={
          <button
            type="button"
            onClick={() => reportsApi.downloadAuditSummaryPdf().then((b) => downloadBlob(b, 'fooderp_audit_summary.pdf'))}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium"
          >
            <FileText className="w-4 h-4" /> Export Audit PDF
          </button>
        }
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs h-fit">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">GST Tax Reconciliation Summary</h2>
          {gst ? (
            <div className="space-y-2.5 text-sm">
              <div className="flex justify-between py-1.5 border-b border-slate-100">
                <span className="text-slate-600">Total Active Invoices</span>
                <span className="font-semibold">{gst.invoice_count}</span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-slate-100">
                <span className="text-slate-600">Total Taxable Value</span>
                <span className="font-semibold">₹{gst.total_taxable_value.toFixed(2)}</span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-slate-100">
                <span className="text-slate-600">CGST Collected</span>
                <span>₹{gst.total_cgst.toFixed(2)}</span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-slate-100">
                <span className="text-slate-600">SGST Collected</span>
                <span>₹{gst.total_sgst.toFixed(2)}</span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-slate-100">
                <span className="text-slate-600">IGST Collected</span>
                <span>₹{gst.total_igst.toFixed(2)}</span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-slate-100 font-semibold text-indigo-700">
                <span>Total Tax Collected</span>
                <span>₹{gst.total_tax_collected.toFixed(2)}</span>
              </div>
              <div className="flex justify-between pt-2 text-base font-bold text-slate-900">
                <span>Grand Total Invoiced</span>
                <span>₹{gst.grand_total.toFixed(2)}</span>
              </div>
            </div>
          ) : (
            <p className="text-xs text-slate-500">Loading GST summary...</p>
          )}
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-3">
          <h2 className="text-sm font-semibold text-slate-900">CSV Audit Registers</h2>
          {csvExports.map((exp) => (
            <button
              key={exp.file}
              type="button"
              onClick={() => exp.fn().then((b) => downloadBlob(b, exp.file))}
              className="w-full flex items-center justify-between p-3 rounded-xl border border-slate-200 hover:bg-slate-50 transition-colors"
            >
              <div className="flex items-center gap-3 text-left">
                <FileSpreadsheet className="w-4 h-4 text-emerald-600 shrink-0" />
                <div>
                  <div className="text-sm font-semibold text-slate-900">{exp.label}</div>
                  <div className="text-xs text-slate-500">{exp.desc}</div>
                </div>
              </div>
              <Download className="w-4 h-4 text-slate-500 shrink-0" />
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};
