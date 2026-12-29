import { apiClient } from '../../../lib/axios';

export async function listNearbyPlaces({
  region = '',
  lat = null,
  lng = null,
  radiusKm = 12,
  search = '',
  category = '',
  disease = '',
  patientType = '',
  priceTier = '',
  minRating = '',
  openMode = 'any',
  openAtTime = '',
  sortBy = 'distance_asc',
} = {}) {
  const params = {
    radius_km: radiusKm,
    open_mode: openMode,
    sort_by: sortBy,
  };

  if (region.trim()) params.region = region.trim();
  if (lat !== null && lng !== null) {
    params.lat = lat;
    params.lng = lng;
  }
  if (search.trim()) params.search = search.trim();
  if (category) params.category = category;
  if (disease) params.disease = disease;
  if (patientType) params.patient_type = patientType;
  if (priceTier) params.price_tier = priceTier;
  if (minRating) params.min_rating = minRating;
  if (openMode === 'at_time' && openAtTime) params.open_at_time = openAtTime;

  const response = await apiClient.get('/nearby-places', { params });
  return response.data.data;
}
