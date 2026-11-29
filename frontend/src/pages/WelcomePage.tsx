import React from 'react';
import { Server, Database, RefreshCw, ArrowRight, ShieldCheck, Terminal, HardDrive } from 'lucide-react';
import { useSystemHealth } from '../hooks/useSystemHealth';
import { StatusCard } from '../components/StatusCard';

export const WelcomePage: React.FC = () => {
  const { health, refresh } = useSystemHealth(10000);

  return (
    <div className="space-y-8">
      {/* Hero Banner */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-8 shadow-sm relative overflow-hidden">
        <div className="max-w-3xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-600"></span>
            Centre for Digital Infrastructure • NIT Tiruchirappalli
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight">
            FoodERP Platform Foundation
          </h1>
          <p className="text-slate-600 text-base leading-relaxed">
            Order-to-Audit Enterprise Resource Planning System for small-scale packaged food manufacturing.
            Phase 1 sets up the resilient decoupled foundation connecting React, FastAPI, and local SQLite.
          </p>

          <div className="pt-2 flex flex-wrap items-center gap-3">
            <button
              onClick={() => refresh()}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold transition-colors shadow-sm"
            >
              <RefreshCw className="w-4 h-4" />
              Check Connections Now
            </button>
            <a
              href="http://127.0.0.1:8000/docs"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 text-sm font-semibold transition-colors border border-slate-200"
            >
              Open FastAPI Interactive Docs
              <ArrowRight className="w-3.5 h-3.5" />
            </a>
          </div>
        </div>
      </div>

      {/* Live System Health Section */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-lg font-bold text-slate-900">System Infrastructure Health</h2>
            <p className="text-xs text-slate-500">Live operational monitoring of core services (Auto-refreshes every 10s)</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <StatusCard
            title="Backend API"
            subtitle="FastAPI Application Service"
            status={health.backend.status}
            message={health.backend.message}
            lastChecked={health.backend.lastChecked}
            endpoint="/api/v1/health"
            icon={<Server className="w-5 h-5 text-blue-600" />}
          />

          <StatusCard
            title="Local SQLite Database Status"
            subtitle="Local Relational Database (SQLAlchemy 2.x)"
            status={health.database.status}
            message={health.database.message}
            lastChecked={health.database.lastChecked}
            endpoint="/api/v1/health/db"
            icon={<Database className="w-5 h-5 text-indigo-600" />}
          />
        </div>
      </div>

      {/* Local SQLite Database Storage Details */}
      <div className="bg-slate-100/80 border border-slate-200 rounded-xl p-5 text-slate-800 space-y-2">
        <div className="flex items-center gap-2 font-semibold text-sm text-slate-900">
          <HardDrive className="w-4 h-4 text-blue-600 flex-shrink-0" />
          <span>Local SQLite Storage Architecture</span>
        </div>
        <p className="text-xs text-slate-600 leading-relaxed">
          The application uses a local SQLite database file stored at <code className="bg-white px-1.5 py-0.5 rounded border border-slate-200 font-mono text-slate-800">backend/data/fooderp.db</code>. The directory is created automatically on application startup. Foreign keys are actively enforced via <code className="bg-white px-1.5 py-0.5 rounded border border-slate-200 font-mono text-slate-800">PRAGMA foreign_keys = ON</code> with a 5000ms busy timeout.
        </p>
      </div>

      {/* Architecture & Phase 1 Highlights */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-2">
          <div className="flex items-center gap-2 text-slate-900 font-semibold text-sm">
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
            <span>Strict Decoupled Design</span>
          </div>
          <p className="text-xs text-slate-500 leading-relaxed">
            React never directly accesses SQLite files. All database queries execute strictly inside the FastAPI backend via SQLAlchemy 2.x, isolating data access behind versioned REST endpoints.
          </p>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-2">
          <div className="flex items-center gap-2 text-slate-900 font-semibold text-sm">
            <Terminal className="w-4 h-4 text-blue-600" />
            <span>Development Proxy</span>
          </div>
          <p className="text-xs text-slate-500 leading-relaxed">
            Vite development proxy routes <code className="text-slate-700 bg-slate-100 px-1 py-0.5 rounded">/api</code> to <code className="text-slate-700 bg-slate-100 px-1 py-0.5 rounded">http://127.0.0.1:8000</code>, ensuring realistic production-aligned API paths with zero cross-origin issues.
          </p>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-2">
          <div className="flex items-center gap-2 text-slate-900 font-semibold text-sm">
            <Database className="w-4 h-4 text-indigo-600" />
            <span>Zero-Config Local Store</span>
          </div>
          <p className="text-xs text-slate-500 leading-relaxed">
            Requires no external database accounts, network credentials, or cloud hosting. Fully self-contained for local offline development, testing, and straightforward file-level backups.
          </p>
        </div>
      </div>
    </div>
  );
};
