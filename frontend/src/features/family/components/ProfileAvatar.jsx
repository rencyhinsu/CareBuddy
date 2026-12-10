import { cn } from '../../../utils/cn';

const GENDER_STYLES = {
  Male: {
    wrapper: 'bg-sky-100 text-sky-700 dark:bg-sky-950/70 dark:text-sky-300',
    accent: 'fill-sky-600/20 stroke-current',
  },
  Female: {
    wrapper: 'bg-rose-100 text-rose-700 dark:bg-rose-950/70 dark:text-rose-300',
    accent: 'fill-rose-600/20 stroke-current',
  },
  Other: {
    wrapper: 'bg-teal-100 text-teal-700 dark:bg-teal-950/70 dark:text-teal-300',
    accent: 'fill-teal-600/20 stroke-current',
  },
};

const SIZE_CLASSES = {
  md: 'h-14 w-14 rounded-2xl',
  lg: 'h-16 w-16 rounded-2xl',
};

function GenderSvg({ gender }) {
  if (gender === 'Female') {
    return (
      <svg viewBox="0 0 24 24" className="h-8 w-8" fill="none" stroke="currentColor" strokeWidth="1.8">
        <path d="M12 3a4.5 4.5 0 0 0-4.5 4.5v1.8c0 .8-.4 1.6-1 2.2M12 3a4.5 4.5 0 0 1 4.5 4.5v1.8c0 .8.4 1.6 1 2.2" />
        <circle cx="12" cy="8.5" r="3.2" />
        <path d="M6.5 20a5.5 5.5 0 0 1 11 0" strokeLinecap="round" />
      </svg>
    );
  }

  if (gender === 'Male') {
    return (
      <svg viewBox="0 0 24 24" className="h-8 w-8" fill="none" stroke="currentColor" strokeWidth="1.8">
        <circle cx="12" cy="8" r="3.5" />
        <path d="M8.5 6.2C9.4 4.8 10.7 4.2 12.2 4.2c1.6 0 2.9.6 3.6 2" strokeLinecap="round" />
        <path d="M5.5 20a6.5 6.5 0 0 1 13 0" strokeLinecap="round" />
      </svg>
    );
  }

  return (
    <svg viewBox="0 0 24 24" className="h-8 w-8" fill="none" stroke="currentColor" strokeWidth="1.8">
      <circle cx="12" cy="8.2" r="3.4" />
      <path d="M6 20a6 6 0 0 1 12 0" strokeLinecap="round" />
    </svg>
  );
}

export function ProfileAvatar({ name, gender, avatarUrl, size = 'md', className }) {
  const sizeClass = SIZE_CLASSES[size] || SIZE_CLASSES.md;
  const style = GENDER_STYLES[gender] || GENDER_STYLES.Other;

  if (avatarUrl) {
    return (
      <img
        src={avatarUrl}
        alt={name || 'Family member'}
        className={cn(
          sizeClass,
          'shrink-0 border border-slate-200 object-cover dark:border-slate-700',
          className,
        )}
      />
    );
  }

  return (
    <div
      aria-label={`${gender || 'Default'} avatar`}
      className={cn(
        sizeClass,
        style.wrapper,
        'flex shrink-0 items-center justify-center border border-black/5 dark:border-white/10',
        className,
      )}
    >
      <GenderSvg gender={gender} />
    </div>
  );
}
