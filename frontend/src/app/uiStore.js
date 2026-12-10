import { create } from 'zustand';

const THEME_STORAGE_KEY = 'carebuddy_theme';

function readInitialTheme() {
  try {
    const saved = window.localStorage.getItem(THEME_STORAGE_KEY);
    if (saved === 'dark' || saved === 'light') return saved;
  } catch {
    // ignore storage access errors
  }
  return 'light';
}

export function applyThemeClass(theme) {
  if (typeof document === 'undefined') return;
  document.documentElement.classList.toggle('dark', theme === 'dark');
}

const initialTheme = readInitialTheme();
applyThemeClass(initialTheme);

export const useUiStore = create((set) => ({
  theme: initialTheme,
  careMode: 'family', // 'family' | 'personal'

  toggleTheme: () =>
    set((state) => {
      const nextTheme = state.theme === 'dark' ? 'light' : 'dark';
      try {
        window.localStorage.setItem(THEME_STORAGE_KEY, nextTheme);
      } catch {
        // ignore storage access errors
      }
      applyThemeClass(nextTheme);
      return { theme: nextTheme };
    }),

  setCareMode: (careMode) => set({ careMode }),
}));
