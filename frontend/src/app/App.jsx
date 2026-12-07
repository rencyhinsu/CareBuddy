import { useEffect } from 'react';
import { QueryClientProvider } from '@tanstack/react-query';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';

import { AppShell } from '../components/layout/AppShell';
import { getActiveLocalSession } from '../features/auth/api/localAuth';
import { DashboardPage } from '../features/dashboard/pages/DashboardPage';
import { queryClient } from '../lib/queryClient';
import { LoginPage } from '../pages/LoginPage';
import { PlaceholderModulePage } from '../pages/PlaceholderModulePage';
import { useAuthStore } from './authStore';
import { ProtectedRoute } from './ProtectedRoute';

function SessionBootstrap({ children }) {
  const { setSession, setProfiles, setBootstrapping, clearSession } = useAuthStore();

  useEffect(() => {
    const session = getActiveLocalSession();
    if (session) {
      setSession({
        accessToken: 'local-session',
        user: session.user,
      });
      setProfiles(session.profiles || []);
    } else {
      clearSession();
    }
    setBootstrapping(false);
  }, [setSession, setProfiles, setBootstrapping, clearSession]);

  return children;
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <SessionBootstrap>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route element={<ProtectedRoute />}>
              <Route element={<AppShell />}>
                <Route path="/" element={<DashboardPage />} />
                <Route
                  path="/medications"
                  element={
                    <PlaceholderModulePage
                      title="Medication Schedules"
                      phase="Phase 3"
                      description="Manage prescriptions, daily dose times, and adherence logs for every family member."
                    />
                  }
                />
                <Route
                  path="/vitals"
                  element={
                    <PlaceholderModulePage
                      title="Vitals & Health Trends"
                      phase="Phase 4"
                      description="Track blood pressure, blood glucose, weight, heart rate, and SpO2 over time."
                    />
                  }
                />
                <Route
                  path="/appointments"
                  element={
                    <PlaceholderModulePage
                      title="Doctor Appointments"
                      phase="Phase 5"
                      description="Schedule visits, record clinical notes, and link follow-up prescriptions."
                    />
                  }
                />
                <Route
                  path="/records"
                  element={
                    <PlaceholderModulePage
                      title="Medical Records Vault"
                      phase="Phase 5"
                      description="Securely store and preview lab reports, prescriptions, and vaccination records."
                    />
                  }
                />
                <Route
                  path="/family"
                  element={
                    <PlaceholderModulePage
                      title="Family Care Circle"
                      phase="Phase 2"
                      description="Create dependent profiles, invite caregivers, and configure Emergency ICE cards."
                    />
                  }
                />
              </Route>
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </SessionBootstrap>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
