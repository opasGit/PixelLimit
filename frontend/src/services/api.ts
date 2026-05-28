import axios from 'axios';

import type { Provider, ProviderId, ProviderUpdateRequest, SystemStatus } from '../types/provider';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000',
  timeout: 5000,
});

export async function getStatus(): Promise<SystemStatus> {
  const response = await api.get<SystemStatus>('/status');
  return response.data;
}

export async function updateProvider(
  providerId: ProviderId,
  payload: ProviderUpdateRequest,
): Promise<Provider> {
  const response = await api.put<Provider>(`/providers/${providerId}`, payload);
  return response.data;
}

export default api;
