import axios from 'axios';
import type { UploadResponse, WorkflowDetail, WorkflowSummary } from '../types/workflow';

const api = axios.create({ baseURL: '/' });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(err);
  },
);

export async function register(username: string, password: string) {
  const { data } = await api.post('/auth/register', { username, password });
  return data;
}

export async function login(username: string, password: string) {
  const { data } = await api.post<{ access_token: string }>('/auth/login', { username, password });
  localStorage.setItem('token', data.access_token);
  return data;
}

export function logout() {
  localStorage.removeItem('token');
}

export async function uploadWorkflows(files: File[]): Promise<UploadResponse> {
  const formData = new FormData();
  files.forEach((f) => formData.append('files', f));
  const { data } = await api.post<UploadResponse>('/workflows/upload', formData);
  return data;
}

export async function listWorkflows(search?: string): Promise<WorkflowSummary[]> {
  const params = search ? { search } : {};
  const { data } = await api.get<WorkflowSummary[]>('/workflows', { params });
  return data;
}

export async function getWorkflow(id: string): Promise<WorkflowDetail> {
  const { data } = await api.get<WorkflowDetail>(`/workflows/${id}`);
  return data;
}

export async function deleteWorkflow(id: string): Promise<void> {
  await api.delete(`/workflows/${id}`);
}
