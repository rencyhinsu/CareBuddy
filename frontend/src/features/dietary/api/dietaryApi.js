import { apiClient } from '../../../lib/axios';

export async function getDietaryOverview() {
  const response = await apiClient.get('/dietary-plans/overview');
  return response.data.data;
}

export async function generateDietaryPlan(payload) {
  const response = await apiClient.post('/dietary-plans/generate', payload);
  return response.data.data;
}

export async function deleteDietaryPlan(planId) {
  const response = await apiClient.delete(`/dietary-plans/${planId}`);
  return response.data.data;
}

export async function toggleLikedRecipe(recipe) {
  const response = await apiClient.post('/dietary-plans/likes/toggle', { recipe });
  return response.data.data;
}

export async function askDietAssistant(payload) {
  const response = await apiClient.post('/dietary-plans/ask', payload);
  return response.data.data;
}
