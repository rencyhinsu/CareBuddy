import { apiClient } from '../../../lib/axios';

export async function listVaccines({
  search = '',
  ageGroup = '',
  disease = '',
  program = '',
  sortBy = 'age_asc',
} = {}) {
  const params = { sort_by: sortBy };
  if (search.trim()) params.search = search.trim();
  if (ageGroup) params.age_group = ageGroup;
  if (disease) params.disease = disease;
  if (program) params.program = program;

  const response = await apiClient.get('/vaccines', { params });
  return response.data.data;
}
