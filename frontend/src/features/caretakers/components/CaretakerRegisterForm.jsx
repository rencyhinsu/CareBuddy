import { useRef, useState } from 'react';
import { Briefcase, FileCheck2, Save, ShieldCheck, Stethoscope, Upload, UserCheck, X } from 'lucide-react';

import { useAuthStore } from '../../../app/authStore';
import { Button } from '../../../components/ui/Button';
import { Input } from '../../../components/ui/Input';
import { cn } from '../../../utils/cn';
import { compressProfileImage } from '../../family/utils/profileHelpers';

const SPECIALTY_OPTIONS = [
  'Elderly Care',
  'Post-Surgery Care',
  'Child / Pediatric Care',
  'Bedridden & Mobility Support',
  'Injection & IV Drip',
  'ICU Home Care',
  'Dementia Care',
  'Physiotherapy Support',
  'Maternity & Newborn Support',
];

const ID_TYPE_OPTIONS = [
  'Aadhaar Card',
  'PAN Card',
  'Passport',
  'Voter ID',
  'Driving License',
];

const SHIFT_OPTIONS = ['Day Shift', 'Night Shift', 'Full Day (24h)', 'Hourly Visit'];

export function CaretakerRegisterForm({
  initialProfile = null,
  onSubmit,
  onCancel,
  isSubmitting = false,
  serverError = '',
}) {
  const user = useAuthStore((state) => state.user);
  const docInputRef = useRef(null);
  const avatarInputRef = useRef(null);
  const isEditing = Boolean(initialProfile);

  const [role, setRole] = useState(initialProfile?.role || 'nurse');
  const [fullName, setFullName] = useState(initialProfile?.full_name || user?.full_name || '');
  const [phone, setPhone] = useState(initialProfile?.phone || user?.phone || '');
  const [workplaceName, setWorkplaceName] = useState(initialProfile?.workplace_name || '');
  const [city, setCity] = useState(initialProfile?.city || 'Surat');
  const [area, setArea] = useState(initialProfile?.area || '');
  const [experienceYears, setExperienceYears] = useState(
    initialProfile?.experience_years ?? 2,
  );
  const [specialties, setSpecialties] = useState(
    initialProfile?.specialties || ['Elderly Care'],
  );
  const [languagesText, setLanguagesText] = useState(
    (initialProfile?.languages || ['English', 'Hindi']).join(', '),
  );
  const [shiftAvailability, setShiftAvailability] = useState(
    initialProfile?.shift_availability || 'Day Shift',
  );
  const [dailyRateInr, setDailyRateInr] = useState(initialProfile?.daily_rate_inr ?? 1500);
  const [bio, setBio] = useState(initialProfile?.bio || '');
  const [avatarUrl, setAvatarUrl] = useState(initialProfile?.avatar_url || null);

  // Mandatory Identity Check
  const [idType, setIdType] = useState(initialProfile?.id_type || 'Aadhaar Card');
  const [idNumber, setIdNumber] = useState(initialProfile ? 'XXXX-0000' : '');
  const [idDocumentUrl, setIdDocumentUrl] = useState(initialProfile?.id_document_url || '');
  const [licenseNumber, setLicenseNumber] = useState(initialProfile?.license_number || '');
  const [localError, setLocalError] = useState('');

  function toggleSpecialty(spec) {
    setSpecialties((prev) =>
      prev.includes(spec) ? prev.filter((item) => item !== spec) : [...prev, spec],
    );
  }

  async function handleDocUpload(event) {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;
    setLocalError('');
    try {
      const compressed = await compressProfileImage(file);
      setIdDocumentUrl(compressed);
    } catch (err) {
      setLocalError(err?.message || 'Could not process identity proof image.');
    }
  }

  async function handleAvatarUpload(event) {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;
    setLocalError('');
    try {
      const compressed = await compressProfileImage(file);
      setAvatarUrl(compressed);
    } catch (err) {
      setLocalError(err?.message || 'Could not process profile photo.');
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setLocalError('');

    if (!workplaceName.trim()) {
      setLocalError('Please enter where you work (Hospital, Clinic, Agency, or Independent).');
      return;
    }
    if (specialties.length === 0) {
      setLocalError('Please select at least one specialty.');
      return;
    }
    if (!idDocumentUrl) {
      setLocalError('Identity check is mandatory: please upload your Government ID image.');
      return;
    }
    if (!isEditing && idNumber.replace(/[\s-]/g, '').length < 4) {
      setLocalError('Please enter your Government ID number (at least last 4 characters).');
      return;
    }
    if (role === 'nurse' && !licenseNumber.trim()) {
      setLocalError('Nursing Council / License registration number is mandatory for Nurses.');
      return;
    }

    const parsedLanguages = languagesText
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);

    const payload = {
      role,
      full_name: fullName.trim(),
      phone: phone.trim(),
      workplace_name: workplaceName.trim(),
      city: city.trim(),
      area: area.trim() || null,
      experience_years: Number(experienceYears) || 0,
      specialties,
      languages: parsedLanguages.length > 0 ? parsedLanguages : ['English', 'Hindi'],
      shift_availability: shiftAvailability,
      daily_rate_inr: dailyRateInr ? Number(dailyRateInr) : null,
      bio: bio.trim() || null,
      avatar_url: avatarUrl,
      id_type: idType,
      id_document_url: idDocumentUrl,
      license_number: licenseNumber.trim() || null,
      is_available: true,
    };

    if (!isEditing || (idNumber && !idNumber.startsWith('XXXX-'))) {
      payload.id_number = idNumber.trim();
    }

    await onSubmit(payload);
  }

  const selectClass =
    'block w-full min-h-11 rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 shadow-xs focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100';

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Role Selector: Nurse vs Caretaker */}
      <div className="space-y-2">
        <span className="block text-sm font-semibold text-slate-800 dark:text-slate-200">
          Registering as
        </span>
        <div className="grid grid-cols-2 gap-3">
          <button
            type="button"
            onClick={() => setRole('nurse')}
            className={cn(
              'flex items-center justify-center gap-2 rounded-xl border px-4 py-3 text-sm font-semibold transition-colors cursor-pointer',
              role === 'nurse'
                ? 'border-teal-600 bg-teal-50 text-teal-800 dark:border-teal-500 dark:bg-teal-950/60 dark:text-teal-300'
                : 'border-slate-300 bg-white text-slate-600 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300',
            )}
          >
            <Stethoscope className="h-4 w-4" />
            Registered Nurse
          </button>
          <button
            type="button"
            onClick={() => setRole('caretaker')}
            className={cn(
              'flex items-center justify-center gap-2 rounded-xl border px-4 py-3 text-sm font-semibold transition-colors cursor-pointer',
              role === 'caretaker'
                ? 'border-teal-600 bg-teal-50 text-teal-800 dark:border-teal-500 dark:bg-teal-950/60 dark:text-teal-300'
                : 'border-slate-300 bg-white text-slate-600 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300',
            )}
          >
            <UserCheck className="h-4 w-4" />
            Caretaker / Attendant
          </button>
        </div>
      </div>

      {/* Basic & Workplace Details */}
      <div className="grid gap-4 sm:grid-cols-2">
        <Input
          id="ct-full-name"
          label="Full name"
          type="text"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          placeholder="e.g., Ananya Desai"
          className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          required
        />

        <Input
          id="ct-phone"
          label="Contact phone number"
          type="tel"
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          placeholder="+91 98765 43210"
          className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          required
        />

        <div className="sm:col-span-2">
          <Input
            id="ct-workplace"
            label="Where you work (Hospital / Clinic / Care Agency / Independent)"
            type="text"
            value={workplaceName}
            onChange={(e) => setWorkplaceName(e.target.value)}
            placeholder="e.g., Kiran Multi Super Speciality Hospital, Surat"
            className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
            required
          />
          <p className="mt-1 flex items-center gap-1 text-xs text-slate-500 dark:text-slate-400">
            <Briefcase className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
            This workplace will be displayed prominently on your CareBuddy dashboard &amp; profile card.
          </p>
        </div>

        <Input
          id="ct-city"
          label="City"
          type="text"
          value={city}
          onChange={(e) => setCity(e.target.value)}
          placeholder="e.g., Surat"
          className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          required
        />

        <Input
          id="ct-area"
          label="Area / Locality (optional)"
          type="text"
          value={area}
          onChange={(e) => setArea(e.target.value)}
          placeholder="e.g., Adajan"
          className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
        />

        <Input
          id="ct-exp"
          label="Experience (years)"
          type="number"
          min={0}
          max={60}
          value={experienceYears}
          onChange={(e) => setExperienceYears(e.target.value)}
          className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          required
        />

        <Input
          id="ct-rate"
          label="Expected fee (₹ per day / visit)"
          type="number"
          min={100}
          max={50000}
          value={dailyRateInr}
          onChange={(e) => setDailyRateInr(e.target.value)}
          className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
        />

        <div className="space-y-1.5">
          <label
            htmlFor="ct-shift"
            className="block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Shift availability
          </label>
          <select
            id="ct-shift"
            value={shiftAvailability}
            onChange={(e) => setShiftAvailability(e.target.value)}
            className={selectClass}
          >
            {SHIFT_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </div>

        <Input
          id="ct-languages"
          label="Languages spoken (comma-separated)"
          type="text"
          value={languagesText}
          onChange={(e) => setLanguagesText(e.target.value)}
          placeholder="English, Hindi, Gujarati"
          className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
        />
      </div>

      {/* Specialties */}
      <div className="space-y-2">
        <span className="block text-sm font-medium text-slate-700 dark:text-slate-300">
          Care Specialties (select at least one)
        </span>
        <div className="flex flex-wrap gap-2">
          {SPECIALTY_OPTIONS.map((spec) => {
            const active = specialties.includes(spec);
            return (
              <button
                key={spec}
                type="button"
                onClick={() => toggleSpecialty(spec)}
                className={cn(
                  'rounded-full border px-3 py-1.5 text-xs font-semibold transition-colors cursor-pointer',
                  active
                    ? 'border-teal-600 bg-teal-600 text-white'
                    : 'border-slate-300 bg-white text-slate-600 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300',
                )}
              >
                {spec}
              </button>
            );
          })}
        </div>
      </div>

      {/* Profile Photo + Bio */}
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="space-y-1.5">
          <label
            htmlFor="ct-bio"
            className="block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Short bio &amp; qualifications (optional)
          </label>
          <textarea
            id="ct-bio"
            rows={2}
            value={bio}
            onChange={(e) => setBio(e.target.value)}
            placeholder="Mention degrees, hospital ward experience, or elderly care skills..."
            className="block w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-teal-600 focus:outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          />
        </div>

        <div className="flex flex-col justify-center gap-2 rounded-xl border border-slate-200 bg-slate-50 p-3.5 dark:border-slate-800 dark:bg-slate-800/40">
          <span className="text-xs font-semibold text-slate-700 dark:text-slate-300">
            Profile Photo (Optional)
          </span>
          <div className="flex items-center gap-3">
            {avatarUrl && (
              <img
                src={avatarUrl}
                alt="Profile preview"
                className="h-12 w-12 rounded-xl object-cover border border-slate-200"
              />
            )}
            <input
              ref={avatarInputRef}
              type="file"
              accept="image/*"
              onChange={handleAvatarUpload}
              className="hidden"
            />
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => avatarInputRef.current?.click()}
            >
              <Upload className="h-3.5 w-3.5" />
              {avatarUrl ? 'Change Photo' : 'Upload Photo'}
            </Button>
          </div>
        </div>
      </div>

      {/* MANDATORY IDENTITY CHECK */}
      <div className="space-y-4 rounded-2xl border-2 border-teal-200 bg-teal-50/50 p-4 sm:p-5 dark:border-teal-900 dark:bg-teal-950/30">
        <div className="flex items-start gap-2.5">
          <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-teal-700 dark:text-teal-400" />
          <div>
            <h3 className="text-sm font-bold text-slate-900 dark:text-white">
              Mandatory Identity Verification Check
            </h3>
            <p className="text-xs text-slate-600 dark:text-slate-300">
              For family safety, every Caretaker/Nurse must complete an identity check. Your ID
              document stays strictly private (only the masked last 4 digits and verification badge
              are shown).
            </p>
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-1.5">
            <label
              htmlFor="ct-id-type"
              className="block text-sm font-medium text-slate-700 dark:text-slate-300"
            >
              Government ID Type *
            </label>
            <select
              id="ct-id-type"
              value={idType}
              onChange={(e) => setIdType(e.target.value)}
              className={selectClass}
            >
              {ID_TYPE_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </div>

          <Input
            id="ct-id-number"
            label="Government ID Number *"
            type="text"
            value={idNumber}
            onChange={(e) => setIdNumber(e.target.value)}
            placeholder="Stored masked (last 4 digits kept)"
            className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
            required={!isEditing}
          />

          {role === 'nurse' && (
            <div className="sm:col-span-2">
              <Input
                id="ct-license"
                label="Nursing Council / License Registration Number *"
                type="text"
                value={licenseNumber}
                onChange={(e) => setLicenseNumber(e.target.value)}
                placeholder="e.g., GNC-2021-48392"
                className="dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
                required
              />
            </div>
          )}

          <div className="sm:col-span-2 space-y-2">
            <span className="block text-sm font-medium text-slate-700 dark:text-slate-300">
              Upload Government ID Proof Image *
            </span>
            <div className="flex flex-wrap items-center gap-3">
              <input
                ref={docInputRef}
                type="file"
                accept="image/*"
                onChange={handleDocUpload}
                className="hidden"
              />
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => docInputRef.current?.click()}
              >
                <Upload className="h-4 w-4" />
                {idDocumentUrl ? 'Replace ID Proof Image' : 'Upload ID Proof Image'}
              </Button>
              {idDocumentUrl && (
                <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700 dark:text-emerald-400">
                  <FileCheck2 className="h-4 w-4" />
                  ID document attached
                </span>
              )}
            </div>
            {idDocumentUrl && (
              <img
                src={idDocumentUrl}
                alt="Identity proof preview"
                className="mt-2 h-24 rounded-xl border border-slate-200 object-cover dark:border-slate-700"
              />
            )}
          </div>
        </div>
      </div>

      {(localError || serverError) && (
        <p className="rounded-xl bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-rose-700 dark:bg-rose-950/60 dark:text-rose-300">
          {localError || serverError}
        </p>
      )}

      <div className="flex flex-wrap items-center justify-end gap-2.5">
        {onCancel && (
          <Button type="button" variant="outline" onClick={onCancel} disabled={isSubmitting}>
            <X className="h-4 w-4" />
            Cancel
          </Button>
        )}
        <Button type="submit" size="lg" disabled={isSubmitting}>
          <Save className="h-4 w-4" />
          {isSubmitting
            ? 'Verifying & Saving...'
            : isEditing
              ? 'Save Profile Changes'
              : 'Complete Identity Check & Register'}
        </Button>
      </div>
    </form>
  );
}
