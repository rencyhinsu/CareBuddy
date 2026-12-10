import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { UserPlus, Users } from 'lucide-react';

import { useAuthStore } from '../../../app/authStore';
import { Card } from '../../../components/ui/Card';
import { getApiErrorMessage } from '../../../utils/errors';
import { createProfile, deleteProfile, listProfiles, updateProfile } from '../api/familyApi';
import { FamilyMemberCard } from '../components/FamilyMemberCard';
import { ProfileForm } from '../components/ProfileForm';

export function FamilyProfilePage() {
  const queryClient = useQueryClient();
  const setStoreProfiles = useAuthStore((state) => state.setProfiles);

  const [editingProfile, setEditingProfile] = useState(null);
  const [formError, setFormError] = useState('');
  const [deletingId, setDeletingId] = useState(null);

  const {
    data: profiles = [],
    isLoading,
    isError,
    error,
  } = useQuery({
    queryKey: ['profiles'],
    queryFn: async () => {
      const items = await listProfiles();
      setStoreProfiles(items);
      return items;
    },
  });

  const createMutation = useMutation({
    mutationFn: createProfile,
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['profiles'] });
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, payload }) => updateProfile(id, payload),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['profiles'] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: deleteProfile,
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['profiles'] });
    },
  });

  async function handleFormSubmit(payload) {
    setFormError('');
    try {
      if (editingProfile) {
        await updateMutation.mutateAsync({ id: editingProfile.id, payload });
        setEditingProfile(null);
      } else {
        await createMutation.mutateAsync(payload);
      }
      return true;
    } catch (err) {
      setFormError(getApiErrorMessage(err));
      return false;
    }
  }

  async function handleDelete(profileId) {
    setDeletingId(profileId);
    try {
      await deleteMutation.mutateAsync(profileId);
      if (editingProfile?.id === profileId) {
        setEditingProfile(null);
      }
    } catch (err) {
      setFormError(getApiErrorMessage(err));
    } finally {
      setDeletingId(null);
    }
  }

  function handleStartEdit(profile) {
    setFormError('');
    setEditingProfile(profile);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  const isSaving = createMutation.isPending || updateMutation.isPending;

  return (
    <div className="space-y-6">
      {/* Add / Edit Profile Tab Panel */}
      <Card className="p-5 sm:p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 pb-3 dark:border-slate-800">
          <div className="inline-flex items-center gap-2 rounded-xl bg-teal-50 px-3.5 py-2 text-sm font-semibold text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
            <UserPlus className="h-4 w-4" />
            {editingProfile ? `Edit Profile: ${editingProfile.full_name}` : 'Add Profile'}
          </div>
          <span className="text-xs text-slate-500 dark:text-slate-400">
            Saved directly to your CareBuddy family circle
          </span>
        </div>

        <ProfileForm
          initialProfile={editingProfile}
          onSubmit={handleFormSubmit}
          onCancelEdit={() => {
            setEditingProfile(null);
            setFormError('');
          }}
          isSubmitting={isSaving}
          serverError={formError}
        />
      </Card>

      {/* Added Family Member Cards */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Users className="h-5 w-5 text-teal-600 dark:text-teal-400" />
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              Family Members ({profiles.length})
            </h2>
          </div>
        </div>

        {isLoading ? (
          <Card className="p-8 text-center text-sm text-slate-500 dark:text-slate-400">
            Loading family member profiles...
          </Card>
        ) : isError ? (
          <Card className="border-rose-200 bg-rose-50 p-5 text-sm font-medium text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">
            {getApiErrorMessage(error, 'Unable to load family profiles.')}
          </Card>
        ) : profiles.length === 0 ? (
          <Card className="p-8 text-center text-sm text-slate-500 dark:text-slate-400">
            No family members added yet. Use the Add Profile tab above to add your first member.
          </Card>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {profiles.map((profile) => (
              <FamilyMemberCard
                key={profile.id}
                profile={profile}
                onEdit={handleStartEdit}
                onDelete={handleDelete}
                isDeleting={deletingId === profile.id}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
