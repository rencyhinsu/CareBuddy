import { apiClient } from '../../../lib/axios';

export async function getCaretakerOverview(params = {}) {
  const response = await apiClient.get('/caretakers/overview', { params });
  return response.data.data;
}

export async function getMyCaretakerDashboard() {
  const response = await apiClient.get('/caretakers/me');
  return response.data.data;
}

export async function registerCaretakerProfile(payload) {
  const response = await apiClient.post('/caretakers/register', payload);
  return response.data.data;
}

export async function updateMyCaretakerProfile(payload) {
  const response = await apiClient.patch('/caretakers/me', payload);
  return response.data.data;
}

export async function createCareConnectionRequest(payload) {
  const response = await apiClient.post('/caretakers/requests', payload);
  return response.data.data;
}

export async function respondToCareRequest(requestId, status) {
  const response = await apiClient.post(`/caretakers/requests/${requestId}/respond`, { status });
  return response.data.data;
}
