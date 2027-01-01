import { useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Briefcase,
  HeartPulse,
  HelpCircle,
  LogOut,
  Moon,
  Sun,
  User,
  UserCircle,
  Users,
} from 'lucide-react';
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';

import { useAuthStore } from '../../app/authStore';
import { useUiStore } from '../../app/uiStore';
import { logoutSession } from '../../features/auth/api/authApi';
import { getMyCaretakerDashboard } from '../../features/caretakers/api/caretakersApi';
import { FAMILY_FEATURES, PERSONAL_FEATURES } from '../../features/navigation/featuresConfig';
import { cn } from '../../utils/cn';

function TopBarIconButton({ label, onClick, isActive = false, children }) {
  return (
    <div className="relative group">
      <button
        type="button"
        onClick={onClick}
        aria-label={label}
        title={label}
        className={cn(
          'inline-flex h-9 w-9 items-center justify-center rounded-xl border transition-colors cursor-pointer',
          isActive
            ? 'border-teal-300 bg-teal-50 text-teal-700 dark:border-teal-700 dark:bg-teal-950/60 dark:text-teal-300'
            : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white',
        )}
      >
        {children}
      </button>
      <span
        role="tooltip"
        className="pointer-events-none absolute left-1/2 top-full z-40 mt-1.5 -translate-x-1/2 whitespace-nowrap rounded-lg bg-slate-900 px-2 py-1 text-[11px] font-medium text-white opacity-0 shadow-sm transition-opacity duration-150 group-hover:opacity-100 dark:bg-slate-700"
      >
        {label}
      </span>
    </div>
  );
}

function ModeToggle({ careMode, onSelectMode, compact = false }) {
  return (
    <div
      role="tablist"
      aria-label="Care mode"
      className={cn(
        'grid grid-cols-2 gap-1 rounded-xl bg-slate-100 p-1 dark:bg-slate-800',
        compact && 'text-xs',
      )}
    >
      <button
        type="button"
        role="tab"
        aria-selected={careMode === 'family'}
        onClick={() => onSelectMode('family')}
        className={cn(
          'inline-flex items-center justify-center gap-1.5 rounded-lg py-2 text-xs font-semibold transition-all cursor-pointer',
          careMode === 'family'
            ? 'bg-white text-teal-700 shadow-xs dark:bg-slate-900 dark:text-teal-300'
            : 'text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white',
        )}
      >
        <Users className="h-3.5 w-3.5" />
        Family
      </button>
      <button
        type="button"
        role="tab"
        aria-selected={careMode === 'personal'}
        onClick={() => onSelectMode('personal')}
        className={cn(
          'inline-flex items-center justify-center gap-1.5 rounded-lg py-2 text-xs font-semibold transition-all cursor-pointer',
          careMode === 'personal'
            ? 'bg-white text-teal-700 shadow-xs dark:bg-slate-900 dark:text-teal-300'
            : 'text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white',
        )}
      >
        <User className="h-3.5 w-3.5" />
        Personal
      </button>
    </div>
  );
}

export function AppShell() {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, accessToken, clearSession } = useAuthStore();
  const { theme, careMode, toggleTheme, setCareMode } = useUiStore();

  const { data: caretakerProfile } = useQuery({
    queryKey: ['caretaker-me'],
    queryFn: getMyCaretakerDashboard,
    enabled: Boolean(accessToken),
    staleTime: 60000,
  });

  useEffect(() => {
    if (PERSONAL_FEATURES.some((item) => location.pathname === item.to)) {
      setCareMode('personal');
    } else if (FAMILY_FEATURES.some((item) => location.pathname === item.to)) {
      setCareMode('family');
    }
  }, [location.pathname, setCareMode]);

  const activeNavItems = careMode === 'family' ? FAMILY_FEATURES : PERSONAL_FEATURES;

  function handleModeSwitch(nextMode) {
    setCareMode(nextMode);
    if (nextMode === 'family') {
      const onFamilyRoute = FAMILY_FEATURES.some((item) => item.to === location.pathname);
      if (!onFamilyRoute) navigate('/ai-chatbot');
    } else {
      const onPersonalRoute = PERSONAL_FEATURES.some((item) => item.to === location.pathname);
      if (!onPersonalRoute) navigate('/hydration');
    }
  }

  async function handleLogout() {
    try {
      await logoutSession();
    } finally {
      clearSession();
      navigate('/login', { replace: true });
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 pb-20 md:pb-0 md:flex dark:bg-slate-950 dark:text-slate-100">
      {/* Desktop Sidebar */}
      <aside className="hidden md:sticky md:top-0 md:flex md:h-screen md:w-64 md:shrink-0 md:flex-col md:border-r md:border-slate-200 md:bg-white dark:md:border-slate-800 dark:md:bg-slate-900">
        <div className="flex h-16 shrink-0 items-center gap-2.5 border-b border-slate-200 px-5 dark:border-slate-800">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-white">
            <HeartPulse className="h-5 w-5" />
          </div>
          <div>
            <p className="text-base font-bold tracking-tight text-slate-900 dark:text-white">
              CareBuddy
            </p>
            <p className="text-xs text-slate-500 dark:text-slate-400">Family Health Hub</p>
          </div>
        </div>

        <div className="shrink-0 border-b border-slate-100 p-3 dark:border-slate-800">
          <ModeToggle careMode={careMode} onSelectMode={handleModeSwitch} />
        </div>

        <nav aria-label="Sidebar navigation" className="flex-1 space-y-1 overflow-y-auto p-3">
          {activeNavItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-teal-50 text-teal-800 dark:bg-teal-950/60 dark:text-teal-300'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white',
                )
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span className="truncate">{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="shrink-0 border-t border-slate-200 p-3 dark:border-slate-800">
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium text-slate-600 hover:bg-rose-50 hover:text-rose-700 dark:text-slate-300 dark:hover:bg-rose-950/40 dark:hover:text-rose-300 cursor-pointer"
          >
            <LogOut className="h-4 w-4" />
            Sign out
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-20 grid min-h-16 grid-cols-[auto_1fr_auto] md:grid-cols-[1fr_auto_1fr] items-center gap-3 border-b border-slate-200 bg-white/95 px-4 py-2 backdrop-blur-sm sm:px-6 dark:border-slate-800 dark:bg-slate-900/95">
          <div className="flex items-center gap-2.5 md:hidden">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-teal-600 text-white">
              <HeartPulse className="h-4 w-4" />
            </div>
            <span className="hidden font-bold text-slate-900 sm:inline dark:text-white">
              CareBuddy
            </span>
          </div>

          <div className="hidden md:block">
            <p className="text-xs font-medium uppercase tracking-wider text-slate-400 dark:text-slate-500">
              {careMode === 'family' ? 'Family Mode' : 'Personal Mode'}
            </p>
            {caretakerProfile && (
              <button
                type="button"
                onClick={() => navigate('/caretaker-connection')}
                className="mt-0.5 inline-flex max-w-[230px] items-center gap-1 truncate text-[11px] font-semibold text-teal-700 hover:underline dark:text-teal-400 cursor-pointer"
                title={`Works at ${caretakerProfile.workplace_name}`}
              >
                <Briefcase className="h-3 w-3 shrink-0" />
                <span className="truncate">
                  {caretakerProfile.role === 'nurse' ? 'Nurse' : 'Caretaker'} •{' '}
                  {caretakerProfile.workplace_name}
                </span>
              </button>
            )}
          </div>

          <p className="truncate text-center text-sm font-semibold text-slate-800 sm:text-base dark:text-slate-100">
            Hello {user?.full_name || 'Guest'}, welcome to CareBuddy
          </p>

          <div className="flex items-center justify-end gap-2">
            <TopBarIconButton
              label="My Profile"
              isActive={location.pathname === '/my-profile'}
              onClick={() => navigate('/my-profile')}
            >
              <UserCircle className="h-4 w-4" />
            </TopBarIconButton>

            <TopBarIconButton
              label={theme === 'dark' ? 'Light Mode' : 'Dark Mode'}
              onClick={toggleTheme}
            >
              {theme === 'dark' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </TopBarIconButton>

            <TopBarIconButton
              label="Help"
              isActive={location.pathname === '/help'}
              onClick={() => navigate('/help')}
            >
              <HelpCircle className="h-4 w-4" />
            </TopBarIconButton>

            <div className="md:hidden">
              <TopBarIconButton label="Sign out" onClick={handleLogout}>
                <LogOut className="h-4 w-4" />
              </TopBarIconButton>
            </div>
          </div>
        </header>

        {/* Mobile Mode Switcher */}
        <div className="border-b border-slate-200 bg-white px-4 py-2 md:hidden dark:border-slate-800 dark:bg-slate-900">
          <ModeToggle careMode={careMode} onSelectMode={handleModeSwitch} compact />
        </div>

        <main className="mx-auto w-full max-w-6xl flex-1 p-4 sm:p-6">
          <Outlet />
        </main>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav
        aria-label="Mobile navigation"
        className="fixed inset-x-0 bottom-0 z-30 flex items-center gap-1 overflow-x-auto border-t border-slate-200 bg-white px-2 py-1.5 md:hidden dark:border-slate-800 dark:bg-slate-900"
      >
        {activeNavItems.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(
                'flex min-w-[76px] flex-1 flex-col items-center justify-center gap-1 rounded-lg px-2 py-1.5 text-[11px] font-medium text-center',
                isActive
                  ? 'bg-teal-50 text-teal-700 dark:bg-teal-950/60 dark:text-teal-300'
                  : 'text-slate-500 dark:text-slate-400',
              )
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            <span className="max-w-[72px] truncate">{label}</span>
          </NavLink>
        ))}
      </nav>
    </div>
  );
}
