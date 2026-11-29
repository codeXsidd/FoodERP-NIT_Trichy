import React from 'react';
import { CheckCircle2, XCircle, Loader2 } from 'lucide-react';
import { ConnectionStatus } from '../types';

interface StatusCardProps {
  title: string;
  subtitle: string;
  status: ConnectionStatus;
  message?: string;
  lastChecked: Date | null;
  endpoint: string;
  icon: React.ReactNode;
}

export const StatusCard: React.FC<StatusCardProps> = ({
  title,
  subtitle,
  status,
  message,
  lastChecked,
  endpoint,
  icon,
}) => {
  const getBadge = () => {
    switch (status) {
      case 'connected':
        return (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
            Connected
          </span>
        );
      case 'checking':
        return (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
            <Loader2 className="w-3.5 h-3.5 text-amber-600 animate-spin" />
            Checking
          </span>
        );
      case 'disconnected':
      default:
        return (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
            <XCircle className="w-3.5 h-3.5 text-rose-600" />
            Disconnected
          </span>
        );
    }
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 bg-slate-100 rounded-lg text-slate-700 border border-slate-200">
            {icon}
          </div>
          <div>
            <h3 className="font-semibold text-slate-900 text-base">{title}</h3>
            <p className="text-xs text-slate-500">{subtitle}</p>
          </div>
        </div>
        <div>{getBadge()}</div>
      </div>

      <div className="space-y-2.5 pt-2 border-t border-slate-100 text-xs">
        <div className="flex justify-between items-center text-slate-600">
          <span className="font-medium text-slate-500">Target Endpoint</span>
          <code className="bg-slate-100 px-2 py-0.5 rounded text-slate-700 font-mono text-[11px]">
            {endpoint}
          </code>
        </div>
        <div className="flex justify-between items-start text-slate-600">
          <span className="font-medium text-slate-500">Details</span>
          <span className="text-slate-800 text-right max-w-[200px] truncate" title={message}>
            {message || '—'}
          </span>
        </div>
        <div className="flex justify-between items-center text-slate-500">
          <span>Last Verified</span>
          <span>{lastChecked ? lastChecked.toLocaleTimeString() : 'Pending'}</span>
        </div>
      </div>
    </div>
  );
};
