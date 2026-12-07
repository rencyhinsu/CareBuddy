import { Navigate, Outlet } from 'react-router-dom';

import { useAuthStore } from './authStore';

export function ProtectedRoute() {
  const { accessToken, isBootstrapping } = useAuthStore();

  if (isBootstrapping) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50">
        <div className="text-sm font-medium text-slate-500">Loading CareBuddy...</div>
      </div>
    );
  }

  if (!accessToken) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}
