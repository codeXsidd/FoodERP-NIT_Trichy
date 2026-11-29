import axios from 'axios';
import { BackendHealthResponse, DbHealthResponse } from '../types';

/**
 * Centralized API client for FoodERP.
 *
 * Requests to '/api' are proxied by Vite dev server to http://127.0.0.1:8000.
 * In production, this can point to the configured backend base URL.
 */
const apiClient = axios.create({
  baseURL: '/api/v1',
  timeout: 5000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const apiService = {
  /**
   * Fetch backend service operational status.
   */
  async checkBackendHealth(): Promise<BackendHealthResponse> {
    const response = await apiClient.get<BackendHealthResponse>('/health');
    return response.data;
  },

  /**
   * Fetch live local SQLite database connectivity status.
   */
  async checkDatabaseHealth(): Promise<DbHealthResponse> {
    const response = await apiClient.get<DbHealthResponse>('/health/db');
    return response.data;
  },
};
