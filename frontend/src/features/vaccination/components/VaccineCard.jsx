import { AlertTriangle, CalendarClock, CheckCircle2, ShieldCheck, Syringe } from 'lucide-react';

import { Card } from '../../../components/ui/Card';
import { cn } from '../../../utils/cn';

export function VaccineCard({ vaccine }) {
  const isFreeUip = vaccine.program.toLowerCase().includes('free');

  return (
    <Card className="flex flex-col justify-between gap-4 p-5">
      <div className="space-y-3.5">
        {/* Header */}
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="flex items-start gap-3 min-w-0">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-teal-50 text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
              <Syringe className="h-5 w-5" />
            </div>
            <div className="min-w-0">
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                {vaccine.name}
              </h2>
              <p className="text-xs font-medium text-slate-500 dark:text-slate-400">
                {vaccine.source_note}
              </p>
            </div>
          </div>

          <span
            className={cn(
              'inline-flex shrink-0 items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold',
              isFreeUip
                ? 'bg-emerald-50 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300'
                : 'bg-sky-50 text-sky-800 dark:bg-sky-950/60 dark:text-sky-300',
            )}
          >
            <ShieldCheck className="h-3.5 w-3.5" />
            {vaccine.program}
          </span>
        </div>

        {/* Disease tags */}
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">For:</span>
          {vaccine.diseases.map((disease) => (
            <span
              key={disease}
              className="inline-flex rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-200"
            >
              {disease}
            </span>
          ))}
        </div>

        {/* Recommended Age & Dose Schedule */}
        <div className="rounded-xl border border-teal-100 bg-teal-50/60 p-3 text-xs dark:border-teal-900/60 dark:bg-teal-950/30">
          <div className="flex items-start gap-2">
            <CalendarClock className="mt-0.5 h-4 w-4 shrink-0 text-teal-700 dark:text-teal-300" />
            <div>
              <p className="font-semibold text-teal-950 dark:text-teal-100">
                Recommended Age: {vaccine.recommended_age}
              </p>
              <p className="mt-0.5 text-teal-800 dark:text-teal-300">
                Schedule: {vaccine.doses_schedule}
              </p>
            </div>
          </div>
        </div>

        {/* Short Summary */}
        <p className="text-sm leading-relaxed text-slate-700 dark:text-slate-300">
          {vaccine.summary}
        </p>

        {/* Advantages & Disadvantages */}
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="rounded-xl bg-emerald-50/70 p-3 dark:bg-emerald-950/25">
            <p className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-emerald-800 dark:text-emerald-300">
              <CheckCircle2 className="h-3.5 w-3.5" />
              Advantages
            </p>
            <ul className="mt-2 space-y-1 text-xs text-slate-700 dark:text-slate-300">
              {vaccine.advantages.map((point) => (
                <li key={point} className="flex items-start gap-1.5">
                  <span className="mt-1 h-1 w-1 shrink-0 rounded-full bg-emerald-600" />
                  <span>{point}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-xl bg-amber-50/80 p-3 dark:bg-amber-950/25">
            <p className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-amber-800 dark:text-amber-300">
              <AlertTriangle className="h-3.5 w-3.5" />
              Disadvantages / Notes
            </p>
            <ul className="mt-2 space-y-1 text-xs text-slate-700 dark:text-slate-300">
              {vaccine.disadvantages.map((point) => (
                <li key={point} className="flex items-start gap-1.5">
                  <span className="mt-1 h-1 w-1 shrink-0 rounded-full bg-amber-600" />
                  <span>{point}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </Card>
  );
}
