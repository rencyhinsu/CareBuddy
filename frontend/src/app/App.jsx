import { useEffect } from 'react';
import { QueryClientProvider } from '@tanstack/react-query';
import { HelpCircle, UserCircle } from 'lucide-react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';

import { AppShell } from '../components/layout/AppShell';
import { fetchMe, refreshAuthSession } from '../features/auth/api/authApi';
import { AiChatbotPage } from '../features/chat/pages/AiChatbotPage';
import { FamilyProfilePage } from '../features/family/pages/FamilyProfilePage';
import { NearbyHospitalsPage } from '../features/nearby/pages/NearbyHospitalsPage';
import { ALL_MODE_FEATURES } from '../features/navigation/featuresConfig';
import { VaccinationPage } from '../features/vaccination/pages/VaccinationPage';
import { queryClient } from '../lib/queryClient';
import { LoginPage } from '../pages/LoginPage';
import { PlaceholderModulePage } from '../pages/PlaceholderModulePage';
import { useAuthStore } from './authStore';
import { ProtectedRoute } from './ProtectedRoute';

function SessionBootstrap({ children }) {
  const { setSession, setProfiles, setBootstrapping, clearSession } = useAuthStore();

  useEffect(() => {
    let active = true;

    async function bootstrap() {
      try {
        const authData = await refreshAuthSession();
        if (!active) return;
        setSession({
          accessToken: authData.access_token,
          user: authData.user,
        });
        const meData = await fetchMe();
        if (!active) return;
        setProfiles(meData.profiles || []);
      } catch {
        if (active) clearSession();
      } finally {
        if (active) setBootstrapping(false);
      }
    }

    bootstrap();
    return () => {
      active = false;
    };
  }, [setSession, setProfiles, setBootstrapping, clearSession]);

  return children;
}

function MyProfilePlaceholderPage() {
  const user = useAuthStore((state) => state.user);

  return (
    <PlaceholderModulePage
      title="My Profile"
      badge="Account"
      icon={UserCircle}
      description="Profile editing and account preferences are currently under development."
    >
      {user && (
        <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm dark:border-slate-800 dark:bg-slate-800/50">
          <p className="text-slate-500 dark:text-slate-400">
            Name:{' '}
            <span className="font-medium text-slate-900 dark:text-white">
              {user.full_name || '—'}
            </span>
          </p>
          <p className="mt-1 text-slate-500 dark:text-slate-400">
            Email:{' '}
            <span className="font-medium text-slate-900 dark:text-white">
              {user.email || '—'}
            </span>
          </p>
          <p className="mt-1 text-slate-500 dark:text-slate-400">
            Phone:{' '}
            <span className="font-medium text-slate-900 dark:text-white">
              {user.phone || '—'}
            </span>
          </p>
        </div>
      )}
    </PlaceholderModulePage>
  );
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
                {/* Default screen after login: AI Chatbot in Family Mode */}
                <Route path="/" element={<Navigate to="/ai-chatbot" replace />} />

                <Route path="/ai-chatbot" element={<AiChatbotPage />} />
                <Route path="/family-profile" element={<FamilyProfilePage />} />
                <Route path="/vaccination" element={<VaccinationPage />} />
                <Route path="/nearby-hospitals" element={<NearbyHospitalsPage />} />

                {ALL_MODE_FEATURES.filter(
                  (item) =>
                    item.to !== '/ai-chatbot' &&
                    item.to !== '/family-profile' &&
                    item.to !== '/vaccination' &&
                    item.to !== '/nearby-hospitals',
                ).map(
                  ({ to, label, icon, modeLabel, description }) => (
                    <Route
                      key={to}
                      path={to}
                      element={
                        <PlaceholderModulePage
                          title={label}
                          badge={modeLabel}
                          icon={icon}
                          description={description}
                        />
                      }
                    />
                  ),
                )}

                <Route path="/my-profile" element={<MyProfilePlaceholderPage />} />
                <Route
                  path="/help"
                  element={
                    <PlaceholderModulePage
                      title="Help & Support"
                      badge="Support"
                      icon={HelpCircle}
                      description="Guides, FAQs, and caregiver support resources will be available here soon."
                    />
                  }
                />
              </Route>
            </Route>
            <Route path="*" element={<Navigate to="/ai-chatbot" replace />} />
          </Routes>
        </SessionBootstrap>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
