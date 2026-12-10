import { HeartPulse } from 'lucide-react';
import { Navigate } from 'react-router-dom';

import { useAuthStore } from '../app/authStore';
import { Card } from '../components/ui/Card';
import { AuthForm } from '../features/auth/components/AuthForm';

export function LoginPage() {
  const { accessToken, isBootstrapping } = useAuthStore();

  if (!isBootstrapping && accessToken) {
    return <Navigate to="/" replace />;
  }

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-b from-teal-50/70 to-slate-50 px-4 py-10 dark:from-slate-950 dark:to-slate-900">
      <div className="w-full max-w-md space-y-6">
        <div className="text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-teal-600 text-white shadow-sm">
            <HeartPulse className="h-6 w-6" />
          </div>
          <h1 className="mt-4 text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
            Welcome to CareBuddy
          </h1>
          <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-300">
            Create your account or log in to your family health dashboard.
          </p>
        </div>

        <Card className="p-6 sm:p-7">
          <AuthForm />
        </Card>
      </div>
    </div>
  );
}
