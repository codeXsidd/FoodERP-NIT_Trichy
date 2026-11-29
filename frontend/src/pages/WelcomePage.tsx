import { useSystemHealth } from '../hooks/useSystemHealth';
import StatusCard from '../components/StatusCard';
import { Activity, Database, RefreshCw, ShieldCheck } from 'lucide-react';

export default function WelcomePage() {
  const { health, checkHealth } = useSystemHealth();

  return (
    <div>
      <section className="overflow-hidden rounded-3xl bg-gradient-to-br from-navy-950 via-navy-900 to-navy-800 px-6 py-9 text-white shadow-soft sm:px-10 sm:py-12">
        <div className="max-w-3xl">
          <div className="inline-flex items-center rounded-full border border-blue-300/20 bg-blue-300/10 px-3 py-1 text-xs font-medium text-blue-200">
            Phase 1 · Project foundation
          </div>
          <h1 className="mt-5 text-3xl font-bold tracking-tight sm:text-4xl">From order to audit, in one connected workflow.</h1>
          <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
            A manufacturing ERP foundation designed to connect field sales, factory production, inventory, billing and monthly audit workflows.
          </p>
          <div className="mt-7 flex flex-wrap items-center gap-3 text-xs text-slate-300">
            <span className="rounded-lg border border-white/10 bg-white/5 px-3 py-2">React + FastAPI</span>
            <span className="rounded-lg border border-white/10 bg-white/5 px-3 py-2">SQLAlchemy 2.x</span>
            <span className="rounded-lg border border-white/10 bg-white/5 px-3 py-2">Local SQLite</span>
          </div>
        </div>
      </section>

      <section className="mt-9">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-blue-700">System status</p>
            <h2 className="mt-1 text-xl font-semibold text-slate-900">Infrastructure health</h2>
            <p className="mt-1 text-sm text-slate-500">These indicators are read from the live backend health endpoints.</p>
          </div>
          <button onClick={() => void checkHealth()} className="inline-flex w-fit items-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-100">
            <RefreshCw size={15} /> Check connections
          </button>
        </div>
        <div className="mt-5 grid gap-4 md:grid-cols-2">
          <StatusCard title="Backend API" description="FastAPI service responding to application requests." state={health.backend} icon={Activity} />
          <StatusCard title="Local SQLite database" description="Local database file opened by the backend and verified with SELECT 1." state={health.database} icon={Database} />
        </div>
        <div className="mt-5 flex items-start gap-3 rounded-2xl border border-blue-100 bg-blue-50/70 p-4 text-sm text-blue-900">
          <ShieldCheck className="mt-0.5 shrink-0 text-blue-700" size={19} />
          <p><strong>Development mode:</strong> SQLite is stored on this machine at <code className="rounded bg-white px-1.5 py-0.5 text-xs">backend/data/fooderp.db</code>. The database file is excluded from Git. No hosted database account is needed.</p>
        </div>
        <p className="mt-4 text-xs text-slate-400">
          {health.lastChecked ? health.lastChecked.toLocaleTimeString() : 'Checking service status…'} · Automatic refresh every 15 seconds
        </p>
      </section>
    </div>
  );
}
