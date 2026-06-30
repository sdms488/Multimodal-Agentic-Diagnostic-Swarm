import axios, { AxiosInstance } from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL as string;

export const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
});

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail = error.response?.data?.detail;
    if (Array.isArray(detail)) {
      error.userMessage = detail
        .map((d: { loc?: (string | number)[]; msg?: string }) => `${d.loc?.join('.')}: ${d.msg}`)
        .join(' | ');
    } else if (typeof detail === 'string') {
      error.userMessage = detail;
    } else {
      error.userMessage = error.message || 'Request failed';
    }
    if (error.response?.status === 401 && !error.config?.url?.includes('/auth/login')) {
      sessionStorage.removeItem('auth_token');
      sessionStorage.removeItem('swarm_session');
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

/* ── Auth ─────────────────────────────────────────────────────────────── */

export async function login(email: string, password: string) {
  const { data } = await api.post('/auth/login', { email, password });
  sessionStorage.setItem('auth_token', data.access_token);
  return { success: true, user: data.user, token: data.access_token } as const;
}

export async function getMe() {
  const { data } = await api.get('/auth/me');
  return data;
}

export async function logout() {
  sessionStorage.removeItem('auth_token');
}

/* ── Machines ─────────────────────────────────────────────────────────── */

export async function getMachines() {
  const { data } = await api.get('/machines');
  return data;
}

export async function getMachineById(id: string) {
  const { data } = await api.get(`/machines/${id}`);
  return data;
}

export async function registerMachine(payload: Record<string, unknown>) {
  const { data } = await api.post('/machines', payload);
  return data;
}

/* ── Diagnosis ────────────────────────────────────────────────────────── */

export async function startDiagnosis(payload: {
  machineId: string;
  query: string;
  imagePath?: string;
  videoPath?: string;
  equipmentType?: string;
  operatingConditions?: string;
}) {
  const { data } = await api.post('/diagnose/start', {
    machine_id: payload.machineId,
    query: payload.query,
    question: payload.query,
    image_path: payload.imagePath,
    video_path: payload.videoPath,
    equipment_type: payload.equipmentType,
    operating_conditions: payload.operatingConditions,
  });
  return data;
}

export function getDiagnosisStreamUrl(diagnosisId: number | string) {
  return `${API_BASE_URL}/diagnose/stream/${diagnosisId}`;
}

export async function getDiagnosisById(id: string) {
  const { data } = await api.get(`/diagnose/${id}`);
  return data;
}

export async function getDiagnosisHistoryByMachine(machineId: string) {
  const { data } = await api.get(`/diagnose/machine/${machineId}/history`);
  return data;
}

/* ── Uploads ──────────────────────────────────────────────────────────── */

export async function uploadManual(file: File, machineId?: string, onProgress?: (pct: number) => void) {
  const form = new FormData();
  form.append('file', file);
  const { data } = await api.post('/upload-manual', form, {
    params: machineId ? { machine_id: machineId } : undefined,
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (evt) => {
      if (onProgress && evt.total) onProgress(Math.round((evt.loaded * 100) / evt.total));
    },
  });
  return data;
}

export async function uploadImage(file: File, machineId?: string, onProgress?: (pct: number) => void) {
  const form = new FormData();
  form.append('file', file);
  const { data } = await api.post('/upload-image', form, {
    params: machineId ? { machine_id: machineId } : undefined,
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (evt) => {
      if (onProgress && evt.total) onProgress(Math.round((evt.loaded * 100) / evt.total));
    },
  });
  return data;
}

export async function uploadVideo(file: File, machineId?: string, onProgress?: (pct: number) => void) {
  const form = new FormData();
  form.append('file', file);
  const { data } = await api.post('/upload-video', form, {
    params: machineId ? { machine_id: machineId } : undefined,
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (evt) => {
      if (onProgress && evt.total) onProgress(Math.round((evt.loaded * 100) / evt.total));
    },
  });
  return data;
}

/* ── Chat ─────────────────────────────────────────────────────────────── */

const CHAT_PREFIX = 'diagnostic_swarm_chat_';

export function loadMessages(diagnosisId: string) {
  const raw = localStorage.getItem(`${CHAT_PREFIX}${diagnosisId}`);
  if (!raw) return [];
  try {
    return JSON.parse(raw);
  } catch {
    return [];
  }
}

export function saveMessages(diagnosisId: string, messages: Record<string, unknown>[]) {
  localStorage.setItem(`${CHAT_PREFIX}${diagnosisId}`, JSON.stringify(messages));
}

export async function askQuestion(diagnosisId: string, question: string, context?: string) {
  const { data } = await api.post('/diagnose/ask', {
    question,
    diagnosis_id: diagnosisId,
    context: context || '',
  });
  return data;
}

/* ── Reports ──────────────────────────────────────────────────────────── */

export async function getReports() {
  const { data } = await api.get('/api/reports');
  return data;
}

export async function getReportById(id: string) {
  const { data } = await api.get(`/api/reports/${id}`);
  return data;
}

export async function downloadReport(id: string) {
  const { data } = await api.get(`/api/reports/${id}/download`, { responseType: 'blob' });
  return data;
}

/* ── Maintenance ──────────────────────────────────────────────────────── */

export async function getMaintenanceHistoryByMachine(machineId: string) {
  const { data } = await api.get(`/maintenance/machine/${machineId}/history`);
  return data;
}

/* ── Platform ─────────────────────────────────────────────────────────── */

export async function getAlerts() {
  const { data } = await api.get('/alerts');
  return data;
}

export async function getActivities() {
  const { data } = await api.get('/activities');
  return data;
}

export async function getDashboardTrends() {
  const { data } = await api.get('/dashboard/trends');
  return data;
}

export async function createReport(payload: Record<string, unknown>) {
  const { data } = await api.post('/reports', payload);
  return data;
}

export async function getCompanies() {
  const { data } = await api.get('/companies');
  return data;
}

export async function getSettings() {
  return { theme: 'light' } as const;
}

export async function updateSettings(updates: Record<string, unknown>) {
  return updates;
}
