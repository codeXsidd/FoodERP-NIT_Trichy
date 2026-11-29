import { CheckCircle2, CircleAlert, LoaderCircle, type LucideIcon } from 'lucide-react';
import type { ConnectionState } from '../types';

type Props = {
  title: string;
  description: string;
  state: ConnectionState;
  icon: LucideIcon;
};

const stateStyles: Record<ConnectionState, string> = {
  checking: 'bg-amber-50 text-amber-700 ring-amber-200',
  connected: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  disconnected: 'bg-rose-50 text-rose-700 ring-rose-200',
};

export default function StatusCard({ title, description, state, icon: Icon }: Props) {
  const StatusIcon = state === 'connected' ? CheckCircle2 : state === 'disconnected' ? CircleAlert : LoaderCircle;
  const label = state === 'connected' ? 'Connected' : state === 'disconnected' ? 'Disconnected' : 'Checking';

  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
      <div className="flex items-start justify-between gap-4">
        <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-slate-100 text-slate-700">
          <Icon size={21} />
        </div>
        <span className={'inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ' + stateStyles[state]}>
          <StatusIcon size={14} className={state === 'checking' ? 'animate-spin' : ''} />
          {label}
        </span>
      </div>
      <h2 className="mt-5 text-base font-semibold text-slate-900">{title}</h2>
      <p className="mt-1 text-sm leading-6 text-slate-500">{description}</p>
    </article>
  );
}
