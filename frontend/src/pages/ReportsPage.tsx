import React, { useEffect, useState } from 'react';
import { Download, FileSpreadsheet } from 'lucide-react';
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

  return (
    <div>
      <PageHeader
        title="Financial & Audit Reports"
        subtitle="GST reconciliation summary and downloadable CSV audit ledgers"
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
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

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
          <h2 className="text-sm font-semibold text-slate-900">CSV Ledger Exports</h2>
          <p className="text-xs text-slate-500">
            Export real-time database ledgers for statutory GST filing, inventory verification, and external audit.
          </p>

          <div className="space-y-3">
            <button
              type="button"
              onClick={() => reportsApi.downloadSalesCsv().then((b) => downloadBlob(b, 'sales_report.csv'))}
              className="w-full flex items-center justify-between p-4 rounded-xl border border-slate-200 hover:bg-slate-50 transition-colors"
            >
              <div className="flex items-center gap-3 text-left">
                <FileSpreadsheet className="w-5 h-5 text-indigo-600" />
                <div>
                  <div className="text-sm font-semibold text-slate-900">Sales & GST Invoice Register</div>
                  <div className="text-xs text-slate-500">All invoices with CGST, SGST, IGST, and dues</div>
                </div>
              </div>
              <Download className="w-4 h-4 text-slate-500" />
            </button>

            <button
              type="button"
              onClick={() => reportsApi.downloadInventoryCsv().then((b) => downloadBlob(b, 'inventory_ledger.csv'))}
              className="w-full flex items-center justify-between p-4 rounded-xl border border-slate-200 hover:bg-slate-50 transition-colors"
            >
              <div className="flex items-center gap-3 text-left">
                <FileSpreadsheet className="w-5 h-5 text-emerald-600" />
                <div>
                  <div className="text-sm font-semibold text-slate-900">Immutable Inventory Ledger</div>
                  <div className="text-xs text-slate-500">Every stock IN/OUT movement with running balances</div>
                </div>
              </div>
              <Download className="w-4 h-4 text-slate-500" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
