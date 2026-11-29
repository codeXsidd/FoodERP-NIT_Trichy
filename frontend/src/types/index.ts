export type ConnectionState = 'checking' | 'connected' | 'disconnected';

export interface HealthResponse {
  status: string;
  service?: string;
  database?: string;
}

export interface SystemHealth {
  backend: ConnectionState;
  database: ConnectionState;
  lastChecked: Date | null;
}
