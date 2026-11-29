import { useState, useEffect, useCallback } from 'react';
import { apiService } from '../services/api';
import { SystemHealth } from '../types';

export function useSystemHealth(autoRefreshIntervalMs: number = 10000) {
  const [health, setHealth] = useState<SystemHealth>({
    backend: { status: 'checking', lastChecked: null },
    database: { status: 'checking', lastChecked: null },
  });

  const checkHealth = useCallback(async () => {
    // 1. Verify Backend Health
    try {
      const backendRes = await apiService.checkBackendHealth();
      if (backendRes.status === 'ok') {
        setHealth((prev) => ({
          ...prev,
          backend: {
            status: 'connected',
            lastChecked: new Date(),
            message: backendRes.service,
          },
        }));
      } else {
        setHealth((prev) => ({
          ...prev,
          backend: {
            status: 'disconnected',
            lastChecked: new Date(),
            message: 'Unexpected backend response',
          },
        }));
      }
    } catch (err: unknown) {
      setHealth((prev) => ({
        ...prev,
        backend: {
          status: 'disconnected',
          lastChecked: new Date(),
          message: 'Backend server unreachable at http://127.0.0.1:8000',
        },
      }));
    }

    // 2. Verify Database Health
    try {
      const dbRes = await apiService.checkDatabaseHealth();
      if (dbRes.status === 'ok' && dbRes.database === 'connected') {
        setHealth((prev) => ({
          ...prev,
          database: {
            status: 'connected',
            lastChecked: new Date(),
            message: 'Connected to local SQLite database (SELECT 1 passed)',
          },
        }));
      } else {
        setHealth((prev) => ({
          ...prev,
          database: {
            status: 'disconnected',
            lastChecked: new Date(),
            message: dbRes.message || 'Database disconnected',
          },
        }));
      }
    } catch (err: any) {
      const errorMsg =
        err.response?.data?.message ||
        'Database unavailable or DATABASE_URL unconfigured';
      setHealth((prev) => ({
        ...prev,
        database: {
          status: 'disconnected',
          lastChecked: new Date(),
          message: errorMsg,
        },
      }));
    }
  }, []);

  useEffect(() => {
    checkHealth();
    if (autoRefreshIntervalMs > 0) {
      const timer = setInterval(checkHealth, autoRefreshIntervalMs);
      return () => clearInterval(timer);
    }
  }, [checkHealth, autoRefreshIntervalMs]);

  return { health, refresh: checkHealth };
}
