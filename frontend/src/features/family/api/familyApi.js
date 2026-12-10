import { apiClient } from '../../../lib/axios';

export async function listProfiles() {
  const response = await apiClient.get('/profiles');
  return response.data.data;
}

export async function createProfile(payload) {
  const response = await apiClient.post('/profiles', payload);
  return response.data.data;
}

export async function updateProfile(profileId, payload) {
  const response = await apiClient.patch(`/profiles/${profileId}`, payload);
  return response.data.data;
}

export async function deleteProfile(profileId) {
  const response = await apiClient.delete(`/profiles/${profileId}`);
  return response.data.data;
}
