import axios from 'axios';
import type { ProcessingResponse } from '../types';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// ─── Request Interceptor ─────────────────────────────────────────────────────
apiClient.interceptors.request.use(
  (config) => {
    const token = sessionStorage.getItem('shadownet_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// ─── Response Interceptor ────────────────────────────────────────────────────
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      sessionStorage.removeItem('shadownet_token');
    }
    return Promise.reject(error);
  }
);

export default apiClient;

// ─── Health ─────────────────────────────────────────────────────────────────
export const checkHealth = () =>
  apiClient.get<{ status: string; service: string }>('/api/health');

// ─── Signals ─────────────────────────────────────────────────────────────────
export const submitSignal = (payload: unknown) =>
  apiClient.post('/api/signals', payload);

export const processSignal = (payload: {
  id: string;
  description: string;
  category: string;
  location?: string;
  severity?: string;
  createdAt?: string;
  media?: unknown;
}) => apiClient.post<ProcessingResponse>('/api/signals/process', payload);

export const getMySignals = (studentId: string) =>
  apiClient.get(`/api/signals?student_id=${studentId}`);

// ─── Problems (Admin) ────────────────────────────────────────────────────────
export const getProblems = () => apiClient.get('/api/problems');

export const getProblemById = (id: string) =>
  apiClient.get(`/api/problems/${id}`);

// --- Analytics & Pipeline (Admin) ---------------------------------------------
const ADMIN_HEADERS = { headers: { 'X-Admin-Token': import.meta.env.VITE_ADMIN_TOKEN || 'shadownet-admin-secret' } };

export const getAnalyticsSummary = () =>
  apiClient.get('/api/analytics/summary', ADMIN_HEADERS);

export const runFullAnalysis = async () => {
  // Step 4: Similarity Analysis
  await apiClient.post('/api/similarity/analyze', {}, ADMIN_HEADERS).catch(() => {});
  // Step 5: Shadow Score Problem Detection
  await apiClient.post('/api/problems/analyze', {}, ADMIN_HEADERS).catch(() => {});
  // Step 7: Explanations Generation
  await apiClient.post('/api/explanations/generate', {}, ADMIN_HEADERS).catch(() => {});
  return getAnalyticsSummary();
};
