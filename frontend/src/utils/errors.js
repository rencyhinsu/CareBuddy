/**
 * Extract a user-friendly error message from an Axios/FastAPI response.
 */
export function getApiErrorMessage(error, fallback = 'Something went wrong. Please try again.') {
  const apiError = error?.response?.data?.error;
  if (apiError?.message) {
    return apiError.message;
  }
  const status = error?.response?.status;
  if (status >= 500 && !apiError) {
    return 'Unable to reach the CareBuddy API server. Please ensure the backend server is running on port 8000.';
  }
  if (typeof error?.message === 'string' && error.message.trim()) {
    return error.message;
  }
  return fallback;
}
