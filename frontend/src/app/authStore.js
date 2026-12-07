import { create } from 'zustand';

export const useAuthStore = create((set) => ({
  accessToken: null,
  user: null,
  profiles: [],
  activeProfileId: null,
  isBootstrapping: true,

  setSession: ({ accessToken, user }) =>
    set((state) => ({
      accessToken: accessToken ?? state.accessToken,
      user: user ?? state.user,
    })),

  setProfiles: (profiles) =>
    set((state) => {
      const hasActive = profiles.some((profile) => profile.id === state.activeProfileId);
      return {
        profiles,
        activeProfileId: hasActive ? state.activeProfileId : profiles[0]?.id ?? null,
      };
    }),

  setActiveProfileId: (activeProfileId) => set({ activeProfileId }),

  setBootstrapping: (isBootstrapping) => set({ isBootstrapping }),

  clearSession: () =>
    set({
      accessToken: null,
      user: null,
      profiles: [],
      activeProfileId: null,
      isBootstrapping: false,
    }),
}));
