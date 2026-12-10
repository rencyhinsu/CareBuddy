import { useEffect, useRef, useState } from 'react';
import { Camera, RotateCcw, Save, UserPlus, X } from 'lucide-react';

import { Button } from '../../../components/ui/Button';
import { Input } from '../../../components/ui/Input';
import {
  BLOOD_GROUP_OPTIONS,
  GENDER_OPTIONS,
  RELATIONSHIP_OPTIONS,
  calculateAgeLabel,
  compressProfileImage,
  getTodayIsoDate,
} from '../utils/profileHelpers';
import { ProfileAvatar } from './ProfileAvatar';

const EMPTY_FORM = {
  full_name: '',
  date_of_birth: '',
  gender: 'Male',
  blood_group: 'O+',
  relationship_label: 'Spouse',
  allergies_summary: '',
  chronic_conditions: '',
  avatar_url: null,
};

function buildInitialState(initialProfile) {
  if (!initialProfile) return EMPTY_FORM;
  return {
    full_name: initialProfile.full_name || '',
    date_of_birth: initialProfile.date_of_birth || '',
    gender: initialProfile.gender || 'Male',
    blood_group: initialProfile.blood_group || 'Unknown',
    relationship_label: initialProfile.relationship_label || 'Family Member',
    allergies_summary: initialProfile.allergies_summary || '',
    chronic_conditions: initialProfile.chronic_conditions || '',
    avatar_url: initialProfile.avatar_url || null,
  };
}

export function ProfileForm({
  initialProfile = null,
  onSubmit,
  onCancelEdit,
  isSubmitting = false,
  serverError = '',
}) {
  const fileInputRef = useRef(null);
  const [form, setForm] = useState(() => buildInitialState(initialProfile));
  const [photoError, setPhotoError] = useState('');

  useEffect(() => {
    setForm(buildInitialState(initialProfile));
    setPhotoError('');
  }, [initialProfile]);

  const isEditing = Boolean(initialProfile);
  const calculatedAge = calculateAgeLabel(form.date_of_birth);
  const todayIso = getTodayIsoDate();

  function updateField(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handlePhotoChange(event) {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;

    setPhotoError('');
    try {
      const compressed = await compressProfileImage(file);
      updateField('avatar_url', compressed);
    } catch (err) {
      setPhotoError(err?.message || 'Could not process image.');
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const payload = {
      full_name: form.full_name.trim(),
      date_of_birth: form.date_of_birth || null,
      gender: form.gender,
      blood_group: form.blood_group || null,
      relationship_label: form.relationship_label,
      allergies_summary: form.allergies_summary.trim() || null,
      chronic_conditions: form.chronic_conditions.trim() || null,
      avatar_url: form.avatar_url,
    };

    const ok = await onSubmit(payload);
    if (ok && !isEditing) {
      setForm(EMPTY_FORM);
    }
  }

  const selectClassName =
    'block w-full min-h-11 rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 shadow-xs transition-colors focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100';

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      {/* Photo or Gender Avatar Preview */}
      <div className="flex flex-col gap-4 rounded-xl border border-slate-200 bg-slate-50/70 p-4 sm:flex-row sm:items-center sm:justify-between dark:border-slate-800 dark:bg-slate-800/40">
        <div className="flex items-center gap-4">
          <ProfileAvatar
            name={form.full_name}
            gender={form.gender}
            avatarUrl={form.avatar_url}
            size="lg"
          />
          <div>
            <p className="text-sm font-semibold text-slate-900 dark:text-white">
              Profile Photo (Optional)
            </p>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {form.avatar_url
                ? 'Custom photo selected.'
                : `Using automatic ${form.gender.toLowerCase()} avatar.`}
            </p>
            {photoError && <p className="mt-1 text-xs font-medium text-rose-600">{photoError}</p>}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            onChange={handlePhotoChange}
            className="hidden"
          />
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => fileInputRef.current?.click()}
          >
            <Camera className="h-4 w-4" />
            {form.avatar_url ? 'Change Photo' : 'Upload Photo'}
          </Button>

          {form.avatar_url && (
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={() => updateField('avatar_url', null)}
            >
              <RotateCcw className="h-4 w-4" />
              Use Avatar
            </Button>
          )}
        </div>
      </div>

      {/* Main Fields */}
      <div className="grid gap-4 sm:grid-cols-2">
        <Input
          id="profile-name"
          label="Full name"
          type="text"
          placeholder="e.g., Meera Sharma"
          value={form.full_name}
          onChange={(e) => updateField('full_name', e.target.value)}
          className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          required
        />

        <div className="space-y-1.5">
          <label
            htmlFor="profile-relationship"
            className="block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Relationship
          </label>
          <select
            id="profile-relationship"
            value={form.relationship_label}
            onChange={(e) => updateField('relationship_label', e.target.value)}
            className={selectClassName}
          >
            {RELATIONSHIP_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </div>

        <Input
          id="profile-dob"
          label="Birthdate"
          type="date"
          max={todayIso}
          value={form.date_of_birth}
          onChange={(e) => updateField('date_of_birth', e.target.value)}
          className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          required
        />

        <div className="space-y-1.5">
          <label
            htmlFor="profile-age"
            className="block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Age (auto-calculated)
          </label>
          <input
            id="profile-age"
            type="text"
            readOnly
            value={calculatedAge || 'Select birthdate'}
            className="block w-full min-h-11 rounded-xl border border-slate-200 bg-slate-100 px-3.5 py-2.5 text-sm font-medium text-slate-700 dark:border-slate-800 dark:bg-slate-800 dark:text-slate-200"
          />
        </div>

        <div className="space-y-1.5">
          <label
            htmlFor="profile-gender"
            className="block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Gender
          </label>
          <select
            id="profile-gender"
            value={form.gender}
            onChange={(e) => updateField('gender', e.target.value)}
            className={selectClassName}
          >
            {GENDER_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </div>

        <div className="space-y-1.5">
          <label
            htmlFor="profile-blood-group"
            className="block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Blood group
          </label>
          <select
            id="profile-blood-group"
            value={form.blood_group}
            onChange={(e) => updateField('blood_group', e.target.value)}
            className={selectClassName}
          >
            {BLOOD_GROUP_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </div>

        <div className="space-y-1.5">
          <label
            htmlFor="profile-allergies"
            className="block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Allergies
          </label>
          <textarea
            id="profile-allergies"
            rows={2}
            placeholder="e.g., Penicillin, Peanuts, Pollen (leave blank if none)"
            value={form.allergies_summary}
            onChange={(e) => updateField('allergies_summary', e.target.value)}
            className="block w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 shadow-xs focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          />
        </div>

        <div className="space-y-1.5">
          <label
            htmlFor="profile-conditions"
            className="block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Serious diseases / chronic conditions
          </label>
          <textarea
            id="profile-conditions"
            rows={2}
            placeholder="e.g., Diabetes, Hypertension, Asthma (leave blank if none)"
            value={form.chronic_conditions}
            onChange={(e) => updateField('chronic_conditions', e.target.value)}
            className="block w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 shadow-xs focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          />
        </div>
      </div>

      {serverError && (
        <p className="rounded-xl bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-rose-700 dark:bg-rose-950/60 dark:text-rose-300">
          {serverError}
        </p>
      )}

      <div className="flex flex-wrap items-center justify-end gap-2.5">
        {isEditing && (
          <Button type="button" variant="outline" onClick={onCancelEdit} disabled={isSubmitting}>
            <X className="h-4 w-4" />
            Cancel
          </Button>
        )}
        <Button type="submit" disabled={isSubmitting}>
          {isEditing ? <Save className="h-4 w-4" /> : <UserPlus className="h-4 w-4" />}
          {isSubmitting
            ? isEditing
              ? 'Saving changes...'
              : 'Adding member...'
            : isEditing
              ? 'Save Changes'
              : 'Add Family Member'}
        </Button>
      </div>
    </form>
  );
}
