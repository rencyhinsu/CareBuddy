import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  Briefcase,
  CheckCircle2,
  Clock,
  Filter,
  MapPin,
  Phone,
  Search,
  Send,
  ShieldCheck,
  Star,
  Stethoscope,
  UserCheck,
  UserPlus,
} from 'lucide-react';

import { useAuthStore } from '../../../app/authStore';
import { Button } from '../../../components/ui/Button';
import { Card } from '../../../components/ui/Card';
import { ExpandableSearch } from '../../../components/ui/ExpandableSearch';
import { cn } from '../../../utils/cn';
import { getApiErrorMessage } from '../../../utils/errors';
import { listProfiles } from '../../family/api/familyApi';
import {
  createCareConnectionRequest,
  getCaretakerOverview,
  registerCaretakerProfile,
  respondToCareRequest,
  updateMyCaretakerProfile,
} from '../api/caretakersApi';
import { CareConnectModal } from '../components/CareConnectModal';
import { CaretakerDashboardPanel } from '../components/CaretakerDashboardPanel';
import { CaretakerRegisterForm } from '../components/CaretakerRegisterForm';

export function CaretakerConnectionPage() {
  const queryClient = useQueryClient();
  const storeProfiles = useAuthStore((state) => state.profiles);
  const setStoreProfiles = useAuthStore((state) => state.setProfiles);

  const [activeOption, setActiveOption] = useState('search'); // 'search' | 'provider'
  const [searchText, setSearchText] = useState('');
  const [roleFilter, setRoleFilter] = useState('all');
  const [cityFilter, setCityFilter] = useState('all');
  const [specialtyFilter, setSpecialtyFilter] = useState('all');
  const [shiftFilter, setShiftFilter] = useState('all');
  const [sortBy, setSortBy] = useState('rating');

  const [connectTarget, setConnectTarget] = useState(null);
  const [connectError, setConnectError] = useState('');
  const [providerError, setProviderError] = useState('');
  const [respondingId, setRespondingId] = useState(null);
  const [banner, setBanner] = useState('');

  const { data: profiles = storeProfiles } = useQuery({
    queryKey: ['profiles'],
    queryFn: async () => {
      const items = await listProfiles();
      setStoreProfiles(items);
      return items;
    },
  });

  const { data: overview, isLoading, isError, error } = useQuery({
    queryKey: [
      'caretaker-overview',
      { searchText, roleFilter, cityFilter, specialtyFilter, shiftFilter, sortBy },
    ],
    queryFn: () =>
      getCaretakerOverview({
        search: searchText,
        role: roleFilter,
        city: cityFilter,
        specialty: specialtyFilter,
        shift: shiftFilter,
        sort_by: sortBy,
      }),
  });

  async function invalidateCaretakerQueries() {
    await Promise.all([
      queryClient.invalidateQueries({ queryKey: ['caretaker-overview'] }),
      queryClient.invalidateQueries({ queryKey: ['caretaker-me'] }),
    ]);
  }

  const registerMutation = useMutation({
    mutationFn: registerCaretakerProfile,
    onSuccess: invalidateCaretakerQueries,
  });

  const updateMutation = useMutation({
    mutationFn: updateMyCaretakerProfile,
    onSuccess: invalidateCaretakerQueries,
  });

  const requestMutation = useMutation({
    mutationFn: createCareConnectionRequest,
    onSuccess: invalidateCaretakerQueries,
  });

  const respondMutation = useMutation({
    mutationFn: ({ requestId, status }) => respondToCareRequest(requestId, status),
    onSuccess: invalidateCaretakerQueries,
  });

  async function handleRegisterSubmit(payload) {
    setProviderError('');
    try {
      const saved = await registerMutation.mutateAsync(payload);
      setBanner(
        `Registered as ${saved.role === 'nurse' ? 'Nurse' : 'Caretaker'} (Identity Verified • Works at ${saved.workplace_name}).`,
      );
      return true;
    } catch (err) {
      setProviderError(getApiErrorMessage(err));
      return false;
    }
  }

  async function handleUpdateSubmit(payload) {
    setProviderError('');
    try {
      await updateMutation.mutateAsync(payload);
      setBanner('Caretaker / Nurse profile updated.');
      return true;
    } catch (err) {
      setProviderError(getApiErrorMessage(err));
      return false;
    }
  }

  async function handleToggleAvailable(nextVal) {
    setProviderError('');
    try {
      await updateMutation.mutateAsync({ is_available: nextVal });
    } catch (err) {
      setProviderError(getApiErrorMessage(err));
    }
  }

  async function handleRespondRequest(requestId, status) {
    setRespondingId(requestId);
    try {
      await respondMutation.mutateAsync({ requestId, status });
      setBanner(`Care request ${status}.`);
    } catch (err) {
      setProviderError(getApiErrorMessage(err));
    } finally {
      setRespondingId(null);
    }
  }

  async function handleSendConnectionRequest(payload) {
    setConnectError('');
    try {
      const req = await requestMutation.mutateAsync(payload);
      setConnectTarget(null);
      setBanner(
        req.status === 'accepted' && req.contact_phone
          ? `Connected with ${req.caretaker_name}! Contact number: ${req.contact_phone}`
          : `Care connection request sent to ${req.caretaker_name}.`,
      );
    } catch (err) {
      setConnectError(getApiErrorMessage(err));
    }
  }

  const myProfile = overview?.my_profile || null;
  const directory = overview?.directory || [];
  const availableCities = overview?.available_cities || [];
  const availableSpecialties = overview?.available_specialties || [];
  const sentRequests = overview?.sent_requests || [];

  const selectClass =
    'min-w-0 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-800 focus:border-teal-600 focus:outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100';

  return (
    <div className="space-y-6">
      {/* Top Card with 2 Clear Mode Options */}
      <Card className="p-5 sm:p-6">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-2 rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
              <Stethoscope className="h-3.5 w-3.5" />
              Family Mode • Caretaker &amp; Nurse Connection
            </div>
            <h1 className="text-xl font-bold text-slate-900 sm:text-2xl dark:text-white">
              Caretaker &amp; Nurse Connection
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-300">
              Search identity-verified nurses and caretakers for your family, or register yourself
              with mandatory ID check and workplace details.
            </p>
          </div>

          {/* 2 Top Options: Search vs Be a Caretaker/Nurse */}
          <div
            role="tablist"
            aria-label="Caretaker connection option"
            className="grid grid-cols-2 gap-2 rounded-2xl bg-slate-100 p-1.5 sm:min-w-[390px] dark:bg-slate-800"
          >
            <button
              type="button"
              role="tab"
              aria-selected={activeOption === 'search'}
              onClick={() => setActiveOption('search')}
              className={cn(
                'inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold transition-all cursor-pointer sm:text-sm',
                activeOption === 'search'
                  ? 'bg-white text-teal-700 shadow-xs dark:bg-slate-900 dark:text-teal-300'
                  : 'text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white',
              )}
            >
              <Search className="h-4 w-4" />
              Search Caretaker / Nurse
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={activeOption === 'provider'}
              onClick={() => setActiveOption('provider')}
              className={cn(
                'inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold transition-all cursor-pointer sm:text-sm',
                activeOption === 'provider'
                  ? 'bg-white text-teal-700 shadow-xs dark:bg-slate-900 dark:text-teal-300'
                  : 'text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white',
              )}
            >
              <UserPlus className="h-4 w-4" />
              {myProfile ? 'My Nurse / Caretaker' : 'Be a Caretaker / Nurse'}
            </button>
          </div>
        </div>

        {/* If user is registered as Caretaker/Nurse, show quick workplace summary bar */}
        {myProfile && (
          <div className="mt-4 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-emerald-200 bg-emerald-50/70 px-3.5 py-2.5 text-xs text-emerald-900 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-200">
            <div className="flex flex-wrap items-center gap-2">
              <ShieldCheck className="h-4 w-4 shrink-0 text-emerald-700 dark:text-emerald-400" />
              <span>
                You are registered as{' '}
                <strong>{myProfile.role === 'nurse' ? 'Nurse' : 'Caretaker'}</strong> •{' '}
                <strong>Works at: {myProfile.workplace_name}</strong> ({myProfile.city})
              </span>
            </div>
            {activeOption !== 'provider' && (
              <button
                type="button"
                onClick={() => setActiveOption('provider')}
                className="font-bold underline cursor-pointer"
              >
                Open My Provider Dashboard &rarr;
              </button>
            )}
          </div>
        )}

        {banner && (
          <div className="mt-3 flex items-center justify-between gap-2 rounded-xl border border-teal-200 bg-teal-50 px-3.5 py-2.5 text-xs font-medium text-teal-900 dark:border-teal-900 dark:bg-teal-950/50 dark:text-teal-200">
            <span>{banner}</span>
            <button
              type="button"
              onClick={() => setBanner('')}
              className="font-bold underline cursor-pointer"
            >
              Dismiss
            </button>
          </div>
        )}
      </Card>

      {/* OPTION 1: SEARCH FOR CARETAKER / NURSE */}
      {activeOption === 'search' ? (
        <div className="space-y-6">
          {/* Search & Filter Controls */}
          <Card className="space-y-3 p-4 sm:p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500 dark:text-slate-400">
                <span className="inline-flex items-center gap-1.5">
                  <Filter className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
                  Showing <strong>{directory.length}</strong> identity-verified nurses &amp;
                  caretakers
                </span>
                {(searchText ||
                  roleFilter !== 'all' ||
                  cityFilter !== 'all' ||
                  specialtyFilter !== 'all' ||
                  shiftFilter !== 'all') && (
                  <button
                    type="button"
                    onClick={() => {
                      setSearchText('');
                      setRoleFilter('all');
                      setCityFilter('all');
                      setSpecialtyFilter('all');
                      setShiftFilter('all');
                    }}
                    className="font-semibold text-teal-700 hover:underline dark:text-teal-400 cursor-pointer"
                  >
                    Reset filters
                  </button>
                )}
              </div>

              <ExpandableSearch
                value={searchText}
                onChange={setSearchText}
                placeholder="Search name, hospital/workplace, specialty..."
                ariaLabel="Search nurses and caretakers"
                expandedWidthClass="w-full sm:w-80"
              />
            </div>

            <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-5">
              <select
                aria-label="Filter by role"
                value={roleFilter}
                onChange={(e) => setRoleFilter(e.target.value)}
                className={selectClass}
              >
                <option value="all">All Roles (Nurses &amp; Caretakers)</option>
                <option value="nurse">Registered Nurses Only</option>
                <option value="caretaker">Caretakers Only</option>
              </select>

              <select
                aria-label="Filter by city"
                value={cityFilter}
                onChange={(e) => setCityFilter(e.target.value)}
                className={selectClass}
              >
                <option value="all">All Cities</option>
                {availableCities.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>

              <select
                aria-label="Filter by specialty"
                value={specialtyFilter}
                onChange={(e) => setSpecialtyFilter(e.target.value)}
                className={selectClass}
              >
                <option value="all">All Specialties</option>
                {availableSpecialties.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>

              <select
                aria-label="Filter by shift"
                value={shiftFilter}
                onChange={(e) => setShiftFilter(e.target.value)}
                className={selectClass}
              >
                <option value="all">Any Shift</option>
                <option value="Day Shift">Day Shift</option>
                <option value="Night Shift">Night Shift</option>
                <option value="Full Day (24h)">Full Day (24h)</option>
                <option value="Hourly Visit">Hourly Visit</option>
              </select>

              <select
                aria-label="Sort results"
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className={selectClass}
              >
                <option value="rating">Top Rated</option>
                <option value="experience">Most Experienced</option>
                <option value="rate_low">Lowest Fee</option>
              </select>
            </div>
          </Card>

          {/* Directory Results Grid */}
          {isLoading ? (
            <Card className="p-8 text-center text-sm text-slate-500 dark:text-slate-400">
              Loading verified nurses and caretakers...
            </Card>
          ) : isError ? (
            <Card className="border-rose-200 bg-rose-50 p-5 text-sm font-medium text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">
              {getApiErrorMessage(error, 'Unable to load caretaker directory.')}
            </Card>
          ) : directory.length === 0 ? (
            <Card className="p-8 text-center text-sm text-slate-500 dark:text-slate-400">
              No matching nurses or caretakers found. Try clearing some filters.
            </Card>
          ) : (
            <div className="grid gap-4 md:grid-cols-2">
              {directory.map((person) => {
                const isNurse = person.role === 'nurse';
                return (
                  <Card key={person.id} className="flex flex-col justify-between gap-4 p-5">
                    <div className="space-y-3">
                      <div className="flex items-start justify-between gap-3">
                        <div className="flex min-w-0 items-start gap-3">
                          {person.avatar_url ? (
                            <img
                              src={person.avatar_url}
                              alt={person.full_name}
                              className="h-12 w-12 shrink-0 rounded-xl border border-slate-200 object-cover"
                            />
                          ) : (
                            <div
                              className={cn(
                                'flex h-12 w-12 shrink-0 items-center justify-center rounded-xl text-white',
                                isNurse ? 'bg-teal-600' : 'bg-indigo-600',
                              )}
                            >
                              {isNurse ? (
                                <Stethoscope className="h-6 w-6" />
                              ) : (
                                <UserCheck className="h-6 w-6" />
                              )}
                            </div>
                          )}

                          <div className="min-w-0">
                            <div className="flex flex-wrap items-center gap-1.5">
                              <h3 className="text-base font-bold text-slate-900 dark:text-white">
                                {person.full_name}
                              </h3>
                              <span
                                className={cn(
                                  'rounded-full px-2 py-0.5 text-[11px] font-semibold',
                                  isNurse
                                    ? 'bg-teal-50 text-teal-800 dark:bg-teal-950/60 dark:text-teal-300'
                                    : 'bg-indigo-50 text-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-300',
                                )}
                              >
                                {isNurse ? 'Nurse' : 'Caretaker'}
                              </span>
                            </div>

                            <div className="mt-1 flex flex-wrap items-center gap-2 text-xs">
                              <span className="inline-flex items-center gap-1 font-semibold text-emerald-700 dark:text-emerald-400">
                                <ShieldCheck className="h-3.5 w-3.5" />
                                ID Verified ({person.id_type})
                              </span>
                              <span className="inline-flex items-center gap-1 font-semibold text-amber-600">
                                <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-500" />
                                {person.rating.toFixed(1)}
                              </span>
                            </div>
                          </div>
                        </div>

                        {person.daily_rate_inr && (
                          <div className="text-right shrink-0">
                            <p className="text-base font-bold text-teal-700 dark:text-teal-400">
                              ₹{person.daily_rate_inr}
                            </p>
                            <p className="text-[10px] text-slate-500 dark:text-slate-400">
                              per day/visit
                            </p>
                          </div>
                        )}
                      </div>

                      {/* Workplace + Location */}
                      <div className="space-y-1 rounded-xl bg-slate-50 p-3 text-xs dark:bg-slate-800/50">
                        <p className="flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-100">
                          <Briefcase className="h-3.5 w-3.5 shrink-0 text-teal-600 dark:text-teal-400" />
                          Works at: {person.workplace_name}
                        </p>
                        <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-slate-600 dark:text-slate-300">
                          <span className="inline-flex items-center gap-1">
                            <MapPin className="h-3.5 w-3.5 text-slate-400" />
                            {person.area ? `${person.area}, ` : ''}
                            {person.city}
                          </span>
                          <span className="inline-flex items-center gap-1">
                            <Clock className="h-3.5 w-3.5 text-slate-400" />
                            {person.shift_availability}
                          </span>
                          <span>{person.experience_years} yrs exp</span>
                        </div>
                      </div>

                      {person.bio && (
                        <p className="text-xs leading-relaxed text-slate-600 dark:text-slate-300">
                          {person.bio}
                        </p>
                      )}

                      <div className="flex flex-wrap gap-1.5">
                        {person.specialties.map((spec) => (
                          <span
                            key={spec}
                            className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300"
                          >
                            {spec}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 dark:border-slate-800">
                      <span className="text-[11px] text-slate-500 dark:text-slate-400">
                        Languages: {person.languages.join(', ')}
                      </span>

                      {person.is_own_profile ? (
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => setActiveOption('provider')}
                        >
                          Manage My Profile
                        </Button>
                      ) : (
                        <Button
                          type="button"
                          size="sm"
                          onClick={() => {
                            setConnectError('');
                            setConnectTarget(person);
                          }}
                        >
                          <Send className="h-3.5 w-3.5" />
                          Connect / Request Care
                        </Button>
                      )}
                    </div>
                  </Card>
                );
              })}
            </div>
          )}

          {/* Sent Connection Requests */}
          {sentRequests.length > 0 && (
            <Card className="p-5 sm:p-6">
              <h2 className="mb-3 text-base font-bold text-slate-900 dark:text-white">
                My Sent Care Requests ({sentRequests.length})
              </h2>
              <div className="space-y-2.5">
                {sentRequests.map((req) => (
                  <div
                    key={req.id}
                    className="flex flex-col justify-between gap-2 rounded-xl border border-slate-200 p-3.5 sm:flex-row sm:items-center dark:border-slate-800"
                  >
                    <div className="space-y-0.5 text-xs">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-sm font-bold text-slate-900 dark:text-white">
                          {req.caretaker_name}
                        </span>
                        <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-semibold capitalize text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                          {req.caretaker_role}
                        </span>
                        <span
                          className={cn(
                            'inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-semibold capitalize',
                            req.status === 'accepted' &&
                              'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300',
                            req.status === 'declined' &&
                              'bg-rose-50 text-rose-700 dark:bg-rose-950/60 dark:text-rose-300',
                            req.status === 'pending' &&
                              'bg-amber-50 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300',
                          )}
                        >
                          {req.status === 'accepted' && <CheckCircle2 className="h-3 w-3" />}
                          {req.status}
                        </span>
                      </div>
                      <p className="text-slate-600 dark:text-slate-300">
                        For: <strong>{req.patient_name}</strong> • {req.preferred_shift} • Works at{' '}
                        {req.caretaker_workplace}
                      </p>
                    </div>

                    {req.contact_phone && (
                      <div className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-50 px-3 py-1.5 text-xs font-bold text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300">
                        <Phone className="h-3.5 w-3.5" />
                        {req.contact_phone}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>
      ) : myProfile ? (
        /* OPTION 2A: REGISTERED PROVIDER DASHBOARD (Shows where he/she works + incoming requests) */
        <CaretakerDashboardPanel
          profile={myProfile}
          onUpdateProfile={handleUpdateSubmit}
          onToggleAvailable={handleToggleAvailable}
          onRespondRequest={handleRespondRequest}
          isUpdating={updateMutation.isPending}
          respondingId={respondingId}
          serverError={providerError}
        />
      ) : (
        /* OPTION 2B: REGISTER AS CARETAKER / NURSE (Identity check mandatory) */
        <Card className="p-5 sm:p-6">
          <div className="mb-5 border-b border-slate-200 pb-4 dark:border-slate-800">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              Register as a Caretaker or Nurse
            </h2>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
              Complete your workplace details and mandatory identity check to get verified, appear
              in searches, and manage requests from your dashboard.
            </p>
          </div>
          <CaretakerRegisterForm
            onSubmit={handleRegisterSubmit}
            isSubmitting={registerMutation.isPending}
            serverError={providerError}
          />
        </Card>
      )}

      {connectTarget && (
        <CareConnectModal
          caretaker={connectTarget}
          profiles={profiles}
          onClose={() => {
            setConnectTarget(null);
            setConnectError('');
          }}
          onSubmit={handleSendConnectionRequest}
          isSubmitting={requestMutation.isPending}
          serverError={connectError}
        />
      )}
    </div>
  );
}
