import {
  Activity,
  CalendarDays,
  FileText,
  HeartPulse,
  Home,
  LogOut,
  Pill,
  Users,
} from 'lucide-react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';

import { useAuthStore } from '../../app/authStore';
import { logoutSession } from '../../features/auth/api/authApi';
import { cn } from '../../utils/cn';

const NAV_ITEMS = [
  { to: '/', label: 'Overview', icon: Home, end: true },
  { to: '/medications', label: 'Meds', icon: Pill },
  { to: '/vitals', label: 'Vitals', icon: Activity },
  { to: '/appointments', label: 'Visits', icon: CalendarDays },
  { to: '/records', label: 'Records', icon: FileText },
  { to: '/family', label: 'Family', icon: Users },
];

export function AppShell() {
  const navigate = useNavigate();
  const { user, profiles, activeProfileId, setActiveProfileId, clearSession } = useAuthStore();

  async function handleLogout() {
    try {
      await logoutSession();
    } finally {
      clearSession();
      navigate('/login', { replace: true });
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 pb-20 md:pb-0 md:flex">
      {/* Desktop Sidebar */}
      <aside className="hidden md:flex md:w-64 md:flex-col md:border-r md:border-slate-200 md:bg-white">
        <div className="flex h-16 items-center gap-2.5 border-b border-slate-200 px-5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-white">
            <HeartPulse className="h-5 w-5" />
          </div>
          <div>
            <p className="text-base font-bold tracking-tight text-slate-900">CareBuddy</p>
            <p className="text-xs text-slate-500">Family Health Hub</p>
          </div>
        </div>

        <nav className="flex-1 space-y-1 p-3">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-teal-50 text-teal-800'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900',
                )
              }
            >
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-slate-200 p-3">
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium text-slate-600 hover:bg-rose-50 hover:text-rose-700 cursor-pointer"
          >
            <LogOut className="h-4 w-4" />
            Sign out
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-20 grid min-h-16 grid-cols-[auto_1fr_auto] md:grid-cols-[1fr_auto_1fr] items-center gap-3 border-b border-slate-200 bg-white/95 px-4 py-2 backdrop-blur-sm sm:px-6">
          <div className="flex items-center gap-2.5 md:hidden">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-teal-600 text-white">
              <HeartPulse className="h-4 w-4" />
            </div>
            <span className="hidden font-bold text-slate-900 sm:inline">CareBuddy</span>
          </div>

          <div className="hidden md:block">
            <p className="text-xs font-medium uppercase tracking-wider text-slate-400">
              Care Dashboard
            </p>
          </div>

          <p className="truncate text-center text-sm font-semibold text-slate-800 sm:text-base">
            Hello {user?.full_name || 'Guest'}, welcome to CareBuddy
          </p>

          <div className="flex items-center justify-end gap-2.5">
            {profiles.length > 0 && (
              <select
                aria-label="Select care profile"
                value={activeProfileId || profiles[0].id}
                onChange={(e) => setActiveProfileId(e.target.value)}
                className="min-h-9 max-w-[150px] sm:max-w-none rounded-xl border border-slate-300 bg-white px-2.5 py-1.5 text-xs sm:text-sm font-medium text-slate-700 focus:border-teal-600 focus:outline-none"
              >
                {profiles.map((profile) => (
                  <option key={profile.id} value={profile.id}>
                    {profile.full_name} ({profile.relationship_label})
                  </option>
                ))}
              </select>
            )}

            <button
              type="button"
              onClick={handleLogout}
              title="Sign out"
              className="inline-flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-100 md:hidden cursor-pointer"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </header>

        <main className="mx-auto w-full max-w-6xl flex-1 p-4 sm:p-6">
          <Outlet />
        </main>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav
        aria-label="Mobile navigation"
        className="fixed inset-x-0 bottom-0 z-30 grid grid-cols-5 border-t border-slate-200 bg-white md:hidden"
      >
        {NAV_ITEMS.slice(0, 5).map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              cn(
                'flex flex-col items-center justify-center gap-1 py-2 text-[11px] font-medium',
                isActive ? 'text-teal-700' : 'text-slate-500',
              )
            }
          >
            <Icon className="h-5 w-5" />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>
    </div>
  );
}
