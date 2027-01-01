import { useState } from 'react';
import { Briefcase, Send, ShieldCheck, X } from 'lucide-react';

import { Button } from '../../../components/ui/Button';
import { Input } from '../../../components/ui/Input';

const SHIFT_OPTIONS = ['Day Shift', 'Night Shift', 'Full Day (24h)', 'Hourly Visit'];

export function CareConnectModal({
  caretaker,
  profiles = [],
  onClose,
  onSubmit,
  isSubmitting = false,
  serverError = '',
}) {
  const [careProfileId, setCareProfileId] = useState(profiles[0]?.id || '');
  const [patientName, setPatientName] = useState('');
  const [preferredShift, setPreferredShift] = useState(
    caretaker.shift_availability || 'Day Shift',
  );
  const [startDate, setStartDate] = useState('');
  const [notes, setNotes] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    await onSubmit({
      target_caretaker_id: caretaker.id,
      care_profile_id: careProfileId || null,
      patient_name: !careProfileId ? patientName.trim() || null : null,
      preferred_shift: preferredShift,
      start_date: startDate || null,
      notes: notes.trim() || null,
    });
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
      aria-label="Send care connection request"
    >
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white shadow-2xl dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4 dark:border-slate-800">
          <div>
            <h2 className="text-base font-bold text-slate-900 dark:text-white">
              Connect with {caretaker.full_name}
            </h2>
            <p className="mt-0.5 flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400">
              <Briefcase className="h-3.5 w-3.5 text-teal-600" />
              {caretaker.workplace_name} • {caretaker.city}
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 cursor-pointer"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4 p-5">
          <div className="flex items-center gap-2 rounded-xl bg-emerald-50 px-3 py-2 text-xs font-medium text-emerald-800 dark:bg-emerald-950/50 dark:text-emerald-300">
            <ShieldCheck className="h-4 w-4 shrink-0" />
            Identity Verified ({caretaker.id_type}). Contact number unlocks once accepted.
          </div>

          <div className="space-y-1.5">
            <label
              htmlFor="req-profile"
              className="block text-sm font-medium text-slate-700 dark:text-slate-300"
            >
              Care needed for
            </label>
            <select
              id="req-profile"
              value={careProfileId}
              onChange={(e) => setCareProfileId(e.target.value)}
              className="block w-full min-h-11 rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
            >
              {profiles.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.full_name} ({p.relationship_label})
                </option>
              ))}
              <option value="">Other family member</option>
            </select>
          </div>

          {!careProfileId && (
            <Input
              id="req-patient-name"
              label="Patient name"
              type="text"
              value={patientName}
              onChange={(e) => setPatientName(e.target.value)}
              placeholder="Enter patient name"
              className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
              required
            />
          )}

          <div className="grid gap-3 sm:grid-cols-2">
            <div className="space-y-1.5">
              <label
                htmlFor="req-shift"
                className="block text-sm font-medium text-slate-700 dark:text-slate-300"
              >
                Preferred shift
              </label>
              <select
                id="req-shift"
                value={preferredShift}
                onChange={(e) => setPreferredShift(e.target.value)}
                className="block w-full min-h-11 rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
              >
                {SHIFT_OPTIONS.map((opt) => (
                  <option key={opt} value={opt}>
                    {opt}
                  </option>
                ))}
              </select>
            </div>

            <Input
              id="req-start-date"
              label="Start date (optional)"
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
            />
          </div>

          <div className="space-y-1.5">
            <label
              htmlFor="req-notes"
              className="block text-sm font-medium text-slate-700 dark:text-slate-300"
            >
              Care instructions / requirements (optional)
            </label>
            <textarea
              id="req-notes"
              rows={2}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="e.g., Post-knee replacement mobility support and evening BP check"
              className="block w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
            />
          </div>

          {serverError && (
            <p className="rounded-xl bg-rose-50 px-3.5 py-2 text-sm font-medium text-rose-700 dark:bg-rose-950/60 dark:text-rose-300">
              {serverError}
            </p>
          )}

          <div className="flex items-center justify-end gap-2 pt-2">
            <Button type="button" variant="outline" onClick={onClose} disabled={isSubmitting}>
              Cancel
            </Button>
            <Button type="submit" disabled={isSubmitting}>
              <Send className="h-4 w-4" />
              {isSubmitting ? 'Sending Request...' : 'Send Care Request'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
