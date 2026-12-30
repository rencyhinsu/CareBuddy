import { apiClient } from '../../../lib/axios';

export async function getChatStatus() {
  const response = await apiClient.get('/chat/status');
  return response.data.data;
}

export async function listChatSessions() {
  const response = await apiClient.get('/chat/sessions');
  return response.data.data;
}

export async function createChatSession({ profileId = null, title = null } = {}) {
  const response = await apiClient.post('/chat/sessions', {
    profile_id: profileId,
    ...(title ? { title } : {}),
  });
  return response.data.data;
}

export async function updateChatSession(sessionId, { profileId, title }) {
  const body = {};
  if (profileId !== undefined) body.profile_id = profileId;
  if (title !== undefined) body.title = title;
  const response = await apiClient.patch(`/chat/sessions/${sessionId}`, body);
  return response.data.data;
}

export async function getChatMessages(sessionId) {
  const response = await apiClient.get(`/chat/sessions/${sessionId}/messages`);
  return response.data.data;
}

export async function sendChatMessage(sessionId, content, language = 'English') {
  const response = await apiClient.post(
    `/chat/sessions/${sessionId}/messages`,
    { content, language },
    { timeout: 45000 },
  );
  return response.data.data;
}

export async function deleteChatSession(sessionId) {
  const response = await apiClient.delete(`/chat/sessions/${sessionId}`);
  return response.data.data;
}
