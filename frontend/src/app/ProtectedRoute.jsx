import { Navigate, Outlet } from 'react-router-dom';

import { useAuthStore } from './authStore';

export function ProtectedRoute() {
  const { accessToken, isBootstrapping } = useAuthStore();

  if (isBootstrapping) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 dark:bg-slate-950">
        <div className="text-sm font-medium text-slate-500 dark:text-slate-400">
          Loading CareBuddy...
        </div>
      </div>
    );
  }

  if (!accessToken) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}
