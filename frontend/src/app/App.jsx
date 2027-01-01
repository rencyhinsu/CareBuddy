import { useEffect } from 'react';
import { QueryClientProvider, useQuery } from '@tanstack/react-query';
import { Briefcase, HelpCircle, ShieldCheck, UserCircle } from 'lucide-react';
import { BrowserRouter, Link, Navigate, Route, Routes } from 'react-router-dom';

import { AppShell } from '../components/layout/AppShell';
import { fetchMe, refreshAuthSession } from '../features/auth/api/authApi';
import { getMyCaretakerDashboard } from '../features/caretakers/api/caretakersApi';
import { CaretakerConnectionPage } from '../features/caretakers/pages/CaretakerConnectionPage';
import { AiChatbotPage } from '../features/chat/pages/AiChatbotPage';
import { DietaryPlanPage } from '../features/dietary/pages/DietaryPlanPage';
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
  const { data: caretakerProfile } = useQuery({
    queryKey: ['caretaker-me'],
    queryFn: getMyCaretakerDashboard,
    enabled: Boolean(user),
  });

  return (
    <PlaceholderModulePage
      title="My Profile"
      badge="Account"
      icon={UserCircle}
      description="Profile editing and account preferences are currently under development."
    >
      {user && (
        <div className="space-y-3 rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm dark:border-slate-800 dark:bg-slate-800/50">
          <div>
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

          {caretakerProfile && (
            <div className="border-t border-slate-200 pt-3 dark:border-slate-700">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1 rounded-full bg-teal-100 px-2.5 py-0.5 text-xs font-semibold text-teal-800 dark:bg-teal-950/70 dark:text-teal-300">
                  {caretakerProfile.role === 'nurse' ? 'Registered Nurse' : 'Registered Caretaker'}
                </span>
                <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 dark:text-emerald-400">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Identity Verified
                </span>
              </div>
              <p className="mt-1.5 flex items-center gap-1.5 font-semibold text-slate-900 dark:text-white">
                <Briefcase className="h-4 w-4 text-teal-600 dark:text-teal-400" />
                Works at: {caretakerProfile.workplace_name} ({caretakerProfile.city})
              </p>
              <Link
                to="/caretaker-connection"
                className="mt-1.5 inline-block text-xs font-semibold text-teal-700 hover:underline dark:text-teal-400"
              >
                Manage Caretaker / Nurse Dashboard &rarr;
              </Link>
            </div>
          )}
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
                <Route path="/caretaker-connection" element={<CaretakerConnectionPage />} />
                <Route path="/dietary-plan" element={<DietaryPlanPage />} />

                {ALL_MODE_FEATURES.filter(
                  (item) =>
                    item.to !== '/ai-chatbot' &&
                    item.to !== '/family-profile' &&
                    item.to !== '/vaccination' &&
                    item.to !== '/nearby-hospitals' &&
                    item.to !== '/caretaker-connection' &&
                    item.to !== '/dietary-plan',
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
