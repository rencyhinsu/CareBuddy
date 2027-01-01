import { useState } from 'react';
import {
  Briefcase,
  CheckCircle2,
  Clock,
  Edit3,
  MapPin,
  Phone,
  ShieldCheck,
  Star,
  Stethoscope,
  UserCheck,
  XCircle,
} from 'lucide-react';

import { Button } from '../../../components/ui/Button';
import { Card } from '../../../components/ui/Card';
import { cn } from '../../../utils/cn';
import { CaretakerRegisterForm } from './CaretakerRegisterForm';

export function CaretakerDashboardPanel({
  profile,
  onUpdateProfile,
  onToggleAvailable,
  onRespondRequest,
  isUpdating = false,
  respondingId = null,
  serverError = '',
}) {
  const [isEditing, setIsEditing] = useState(false);

  if (isEditing) {
    return (
      <Card className="p-5 sm:p-6">
        <div className="mb-5 flex items-center justify-between border-b border-slate-200 pb-3 dark:border-slate-800">
          <h2 className="text-base font-bold text-slate-900 dark:text-white">
            Edit Your Caretaker / Nurse Profile
          </h2>
        </div>
        <CaretakerRegisterForm
          initialProfile={profile}
          isSubmitting={isUpdating}
          serverError={serverError}
          onCancel={() => setIsEditing(false)}
          onSubmit={async (payload) => {
            const ok = await onUpdateProfile(payload);
            if (ok) setIsEditing(false);
          }}
        />
      </Card>
    );
  }

  const isNurse = profile.role === 'nurse';

  return (
    <div className="space-y-6">
      {/* Main Provider Dashboard Card — Prominently shows Workplace + Identity Verification */}
      <Card className="border-teal-200 bg-gradient-to-br from-teal-50/70 via-white to-white p-5 sm:p-6 dark:border-teal-900 dark:from-teal-950/30 dark:via-slate-900 dark:to-slate-900">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div className="flex items-start gap-4">
            {profile.avatar_url ? (
              <img
                src={profile.avatar_url}
                alt={profile.full_name}
                className="h-16 w-16 rounded-2xl border border-slate-200 object-cover dark:border-slate-700"
              />
            ) : (
              <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl bg-teal-600 text-white">
                {isNurse ? <Stethoscope className="h-7 w-7" /> : <UserCheck className="h-7 w-7" />}
              </div>
            )}

            <div className="space-y-1.5">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                  {profile.full_name}
                </h2>
                <span className="inline-flex items-center gap-1 rounded-full bg-teal-600 px-2.5 py-0.5 text-xs font-semibold text-white">
                  {isNurse ? 'Registered Nurse' : 'Registered Caretaker'}
                </span>
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-bold text-emerald-800 dark:bg-emerald-950/70 dark:text-emerald-300">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Identity Verified ({profile.id_type} • {profile.id_number_masked})
                </span>
              </div>

              {/* Where He/She Works — Prominently Displayed */}
              <div className="flex flex-wrap items-center gap-2 rounded-xl border border-teal-200 bg-white px-3 py-2 text-sm font-semibold text-slate-900 shadow-2xs dark:border-teal-900 dark:bg-slate-900 dark:text-white">
                <Briefcase className="h-4 w-4 shrink-0 text-teal-600 dark:text-teal-400" />
                <span>Works at: {profile.workplace_name}</span>
                <span className="text-xs font-normal text-slate-500 dark:text-slate-400">
                  • {profile.area ? `${profile.area}, ` : ''}
                  {profile.city}
                </span>
              </div>

              <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-600 dark:text-slate-300">
                <span className="inline-flex items-center gap-1">
                  <Phone className="h-3.5 w-3.5 text-slate-400" />
                  {profile.phone}
                </span>
                <span className="inline-flex items-center gap-1">
                  <Clock className="h-3.5 w-3.5 text-slate-400" />
                  {profile.shift_availability}
                </span>
                <span>{profile.experience_years} yrs experience</span>
                {profile.daily_rate_inr && (
                  <span className="font-semibold text-teal-700 dark:text-teal-400">
                    ₹{profile.daily_rate_inr}/day
                  </span>
                )}
                <span className="inline-flex items-center gap-1 font-semibold text-amber-600">
                  <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-500" />
                  {profile.rating.toFixed(1)}
                </span>
              </div>

              {profile.license_number && (
                <p className="text-xs text-slate-600 dark:text-slate-300">
                  Nursing License / Reg No:{' '}
                  <strong className="text-slate-900 dark:text-white">{profile.license_number}</strong>
                </p>
              )}
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={isUpdating}
              onClick={() => onToggleAvailable(!profile.is_available)}
              className={cn(
                profile.is_available
                  ? 'border-emerald-300 bg-emerald-50 text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950/50 dark:text-emerald-300'
                  : 'border-slate-300 text-slate-600',
              )}
            >
              {profile.is_available ? 'Available for Care' : 'Currently Unavailable'}
            </Button>
            <Button type="button" variant="outline" size="sm" onClick={() => setIsEditing(true)}>
              <Edit3 className="h-3.5 w-3.5" />
              Edit Details
            </Button>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-1.5">
          {profile.specialties.map((spec) => (
            <span
              key={spec}
              className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300"
            >
              {spec}
            </span>
          ))}
        </div>
      </Card>

      {/* Incoming Family Care Requests */}
      <Card className="p-5 sm:p-6">
        <div className="mb-4 flex items-center justify-between border-b border-slate-200 pb-3 dark:border-slate-800">
          <div>
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              Incoming Care Requests ({profile.incoming_requests.length})
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Families requesting your Caretaker/Nurse support. Accept to share your contact details.
            </p>
          </div>
          <span className="inline-flex items-center gap-1 text-xs text-slate-500 dark:text-slate-400">
            <MapPin className="h-3.5 w-3.5" />
            {profile.city}
          </span>
        </div>

        {profile.incoming_requests.length === 0 ? (
          <p className="py-6 text-center text-sm text-slate-500 dark:text-slate-400">
            No incoming care requests yet. Your verified listing is visible in Search when
            available.
          </p>
        ) : (
          <div className="space-y-3">
            {profile.incoming_requests.map((req) => (
              <div
                key={req.id}
                className="flex flex-col justify-between gap-3 rounded-xl border border-slate-200 p-4 sm:flex-row sm:items-center dark:border-slate-800"
              >
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-sm font-bold text-slate-900 dark:text-white">
                      Patient: {req.patient_name}
                    </span>
                    <span
                      className={cn(
                        'rounded-full px-2.5 py-0.5 text-[11px] font-semibold capitalize',
                        req.status === 'accepted' &&
                          'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300',
                        req.status === 'declined' &&
                          'bg-rose-50 text-rose-700 dark:bg-rose-950/60 dark:text-rose-300',
                        req.status === 'pending' &&
                          'bg-amber-50 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300',
                      )}
                    >
                      {req.status}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 dark:text-slate-300">
                    Shift: <strong>{req.preferred_shift}</strong>
                    {req.start_date ? ` • Start Date: ${req.start_date}` : ''}
                  </p>
                  {req.notes && (
                    <p className="text-xs text-slate-500 dark:text-slate-400">Note: {req.notes}</p>
                  )}
                </div>

                {req.status === 'pending' && (
                  <div className="flex items-center gap-2">
                    <Button
                      type="button"
                      size="sm"
                      disabled={respondingId === req.id}
                      onClick={() => onRespondRequest(req.id, 'accepted')}
                      className="bg-emerald-600 hover:bg-emerald-700 text-white text-xs"
                    >
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Accept
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      disabled={respondingId === req.id}
                      onClick={() => onRespondRequest(req.id, 'declined')}
                      className="border-rose-300 text-rose-700 text-xs dark:border-rose-800 dark:text-rose-300"
                    >
                      <XCircle className="h-3.5 w-3.5" />
                      Decline
                    </Button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
