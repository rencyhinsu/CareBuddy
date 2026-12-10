import { useState } from 'react';
import { Droplet, Edit3, ShieldAlert, Trash2 } from 'lucide-react';

import { Button } from '../../../components/ui/Button';
import { Card } from '../../../components/ui/Card';
import { calculateAgeLabel } from '../utils/profileHelpers';
import { ProfileAvatar } from './ProfileAvatar';

export function FamilyMemberCard({ profile, onEdit, onDelete, isDeleting = false }) {
  const [confirmingDelete, setConfirmingDelete] = useState(false);

  const ageLabel =
    calculateAgeLabel(profile.date_of_birth) ||
    (profile.age_years !== null && profile.age_years !== undefined
      ? `${profile.age_years} years`
      : 'Not set');

  return (
    <Card className="flex flex-col justify-between gap-4 p-5">
      <div className="space-y-4">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3.5 min-w-0">
            <ProfileAvatar
              name={profile.full_name}
              gender={profile.gender}
              avatarUrl={profile.avatar_url}
              size="md"
            />
            <div className="min-w-0">
              <h3 className="truncate text-base font-bold text-slate-900 dark:text-white">
                {profile.full_name}
              </h3>
              <div className="mt-1 flex flex-wrap items-center gap-1.5">
                <span className="inline-flex rounded-full bg-teal-50 px-2.5 py-0.5 text-xs font-semibold text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
                  {profile.relationship_label}
                </span>
                {profile.gender && (
                  <span className="inline-flex rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                    {profile.gender}
                  </span>
                )}
              </div>
            </div>
          </div>

          {profile.blood_group && (
            <span className="inline-flex shrink-0 items-center gap-1 rounded-xl bg-rose-50 px-2.5 py-1 text-xs font-bold text-rose-700 dark:bg-rose-950/60 dark:text-rose-300">
              <Droplet className="h-3.5 w-3.5" />
              {profile.blood_group}
            </span>
          )}
        </div>

        <dl className="grid grid-cols-2 gap-2.5 rounded-xl bg-slate-50 p-3 text-xs dark:bg-slate-800/50">
          <div>
            <dt className="text-slate-500 dark:text-slate-400">Age</dt>
            <dd className="mt-0.5 font-semibold text-slate-900 dark:text-white">{ageLabel}</dd>
          </div>
          <div>
            <dt className="text-slate-500 dark:text-slate-400">Birthdate</dt>
            <dd className="mt-0.5 font-semibold text-slate-900 dark:text-white">
              {profile.date_of_birth || 'Not set'}
            </dd>
          </div>
        </dl>

        <div className="space-y-2 text-xs">
          <div className="flex items-start gap-2">
            <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-600 dark:text-amber-400" />
            <p className="text-slate-600 dark:text-slate-300">
              <span className="font-semibold text-slate-800 dark:text-slate-100">Allergies: </span>
              {profile.allergies_summary || 'None reported'}
            </p>
          </div>
          <div className="flex items-start gap-2">
            <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0 text-rose-600 dark:text-rose-400" />
            <p className="text-slate-600 dark:text-slate-300">
              <span className="font-semibold text-slate-800 dark:text-slate-100">
                Serious diseases:{' '}
              </span>
              {profile.chronic_conditions || 'None reported'}
            </p>
          </div>
        </div>
      </div>

      <div className="flex items-center justify-end gap-2 border-t border-slate-100 pt-3 dark:border-slate-800">
        {confirmingDelete ? (
          <>
            <span className="mr-auto text-xs font-medium text-rose-600 dark:text-rose-400">
              Remove member?
            </span>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={() => setConfirmingDelete(false)}
              disabled={isDeleting}
            >
              Cancel
            </Button>
            <Button
              type="button"
              size="sm"
              className="bg-rose-600 hover:bg-rose-700 text-white"
              disabled={isDeleting}
              onClick={async () => {
                await onDelete(profile.id);
                setConfirmingDelete(false);
              }}
            >
              {isDeleting ? 'Deleting...' : 'Confirm Delete'}
            </Button>
          </>
        ) : (
          <>
            <Button type="button" variant="outline" size="sm" onClick={() => onEdit(profile)}>
              <Edit3 className="h-3.5 w-3.5" />
              Edit
            </Button>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              className="text-rose-600 hover:bg-rose-50 hover:text-rose-700 dark:text-rose-400 dark:hover:bg-rose-950/50"
              onClick={() => setConfirmingDelete(true)}
            >
              <Trash2 className="h-3.5 w-3.5" />
              Delete
            </Button>
          </>
        )}
      </div>
    </Card>
  );
}
