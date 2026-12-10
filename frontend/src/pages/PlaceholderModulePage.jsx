import { Clock } from 'lucide-react';

import { Card } from '../components/ui/Card';

export function PlaceholderModulePage({
  title,
  badge = 'Coming Soon',
  description,
  icon: Icon,
  children,
}) {
  return (
    <div className="flex min-h-[60vh] items-center justify-center">
      <Card className="w-full max-w-xl p-6 text-center sm:p-8">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-teal-50 text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
          {Icon ? <Icon className="h-6 w-6" /> : <Clock className="h-6 w-6" />}
        </div>

        <div className="mt-4 flex flex-wrap items-center justify-center gap-2">
          <span className="inline-flex rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
            {badge}
          </span>
          <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800 dark:bg-amber-950/50 dark:text-amber-300">
            <Clock className="h-3 w-3" />
            Work in Progress
          </span>
        </div>

        <h1 className="mt-4 text-xl font-bold text-slate-900 sm:text-2xl dark:text-white">
          {title}
        </h1>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">{description}</p>
        <p className="mt-3 text-xs font-medium text-slate-400 dark:text-slate-500">
          This feature is soon to be developed.
        </p>

        {children && <div className="mt-6 text-left">{children}</div>}
      </Card>
    </div>
  );
}
