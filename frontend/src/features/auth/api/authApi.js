import { apiClient } from '../../../lib/axios';

export async function checkEmailExists(email) {
  const response = await apiClient.post('/auth/check-email', { email });
  return response.data.data;
}

export async function registerUser({ fullName, email, phone, password }) {
  const response = await apiClient.post('/auth/register', {
    full_name: fullName,
    email,
    phone,
    password,
  });
  return response.data.data;
}

export async function loginUser({ identifier, password }) {
  const response = await apiClient.post('/auth/login', {
    identifier,
    password,
  });
  return response.data.data;
}

export async function forgotPassword({ email, phone, newPassword }) {
  const response = await apiClient.post('/auth/forgot-password', {
    email,
    phone,
    new_password: newPassword,
  });
  return response.data.data;
}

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
