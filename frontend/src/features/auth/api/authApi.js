import { apiClient } from '../../../lib/axios';

export async function requestOtp({ channel = 'email', identifier }) {
  const response = await apiClient.post('/auth/otp/request', {
    channel,
    identifier,
    purpose: 'login',
  });
  return response.data.data;
}

export async function verifyOtp({ channel = 'email', identifier, otp, fullName }) {
  const response = await apiClient.post('/auth/otp/verify', {
    channel,
    identifier,
    otp,
    ...(fullName ? { full_name: fullName } : {}),
  });
  return response.data.data;
}

export async function refreshAuthSession() {
  const response = await apiClient.post('/auth/refresh');
  return response.data.data;
}

export async function fetchMe() {
  const response = await apiClient.get('/users/me');
  return response.data.data;
}

export async function logoutSession() {
  await apiClient.post('/auth/logout');
}
