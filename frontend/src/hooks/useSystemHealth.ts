import { useCallback, useEffect, useState } from 'react';
import { api } from '../services/api';
import type { HealthResponse, SystemHealth } from '../types';

const initialHealth: SystemHealth = {
  backend: 'checking',
  database: 'checking',
  lastChecked: null,
};

export function useSystemHealth() {
  const [health, setHealth] = useState<SystemHealth>(initialHealth);

  const checkHealth = useCallback(async () => {
    setHealth((current) => ({ ...current, backend: 'checking', database: 'checking' }));
    try {
      const backendResponse = await api.get<HealthResponse>('/health');
      if (backendResponse.data.status !== 'ok') throw new Error('Backend health check failed');
      setHealth((current) => ({ ...current, backend: 'connected' }));

      const databaseResponse = await api.get<HealthResponse>('/health/db');
      setHealth({
        backend: 'connected',
        database: databaseResponse.data.status === 'ok' && databaseResponse.data.database === 'connected'
          ? 'connected'
          : 'disconnected',
        lastChecked: new Date(),
      });
    } catch {
      setHealth((current) => ({
        backend: current.backend === 'connected' ? 'connected' : 'disconnected',
        database: 'disconnected',
        lastChecked: new Date(),
      }));
    }
  }, []);

  useEffect(() => {
    void checkHealth();
    const interval = window.setInterval(() => void checkHealth(), 15000);
    return () => window.clearInterval(interval);
  }, [checkHealth]);

  return { health, checkHealth };
}
