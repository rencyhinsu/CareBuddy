import { Activity, CalendarDays, FileText, Pill, ShieldAlert, Users } from 'lucide-react';
import { Link } from 'react-router-dom';

import { useAuthStore } from '../../../app/authStore';
import { Card } from '../../../components/ui/Card';

const QUICK_MODULES = [
  {
    to: '/medications',
    title: 'Medications',
    description: 'Daily dosage schedules and one-tap adherence tracking.',
    icon: Pill,
    phase: 'Phase 3',
  },
  {
    to: '/vitals',
    title: 'Vitals & Trends',
    description: 'Blood pressure, glucose, heart rate, and weight logs.',
    icon: Activity,
    phase: 'Phase 4',
  },
  {
    to: '/appointments',
    title: 'Appointments',
    description: 'Doctor visits, clinic locations, and follow-up notes.',
    icon: CalendarDays,
    phase: 'Phase 5',
  },
  {
    to: '/records',
    title: 'Medical Records',
    description: 'Encrypted lab reports, prescriptions, and imaging vault.',
    icon: FileText,
    phase: 'Phase 5',
  },
  {
    to: '/family',
    title: 'Family Care Circle',
    description: 'Manage dependents, caregivers, and Emergency ICE cards.',
    icon: Users,
    phase: 'Phase 2',
  },
];

export function DashboardPage() {
  const { user, profiles, activeProfileId } = useAuthStore();
  const activeProfile =
    profiles.find((profile) => profile.id === activeProfileId) || profiles[0] || null;

  return (
    <div className="space-y-6">
      <section className="rounded-2xl bg-gradient-to-r from-teal-700 to-teal-600 p-6 text-white shadow-sm">
        <p className="text-xs font-semibold uppercase tracking-wider text-teal-100">
          CareBuddy Workspace
        </p>
        <h1 className="mt-1 text-2xl font-bold sm:text-3xl">
          Welcome, {user?.full_name || activeProfile?.full_name || 'Caregiver'}
        </h1>
        <p className="mt-2 max-w-2xl text-sm text-teal-50">
          Active care profile:{' '}
          <span className="font-semibold">
            {activeProfile
              ? `${activeProfile.full_name} (${activeProfile.relationship_label})`
              : 'Personal Profile'}
          </span>
          . Authentication and responsive navigation are live—ready to build out family care modules
          next.
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {QUICK_MODULES.map(({ to, title, description, icon: Icon, phase }) => (
          <Link key={to} to={to} className="group block">
            <Card className="h-full transition-all group-hover:border-teal-300 group-hover:shadow-sm">
              <div className="flex items-start justify-between">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-teal-50 text-teal-700">
                  <Icon className="h-5 w-5" />
                </div>
                <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-600">
                  {phase}
                </span>
              </div>
              <h2 className="mt-4 text-base font-semibold text-slate-900">{title}</h2>
              <p className="mt-1 text-sm text-slate-600">{description}</p>
            </Card>
          </Link>
        ))}

        <Card className="border-amber-200 bg-amber-50/50">
          <div className="flex items-start justify-between">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-amber-100 text-amber-700">
              <ShieldAlert className="h-5 w-5" />
            </div>
            <span className="rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-medium text-amber-800">
              ICE Ready
            </span>
          </div>
          <h2 className="mt-4 text-base font-semibold text-slate-900">Emergency Summary</h2>
          <p className="mt-1 text-sm text-slate-600">
            Blood group, allergies, and emergency contacts will appear here once configured in Phase
            2.
          </p>
        </Card>
      </section>
    </div>
  );
}
