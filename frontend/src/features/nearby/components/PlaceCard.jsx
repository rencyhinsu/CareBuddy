import {
  Clock,
  ExternalLink,
  MapPin,
  Navigation,
  Phone,
  Star,
  Tag,
  Users,
} from 'lucide-react';

import { Button } from '../../../components/ui/Button';
import { Card } from '../../../components/ui/Card';
import { cn } from '../../../utils/cn';

const CATEGORY_BADGES = {
  Hospital: 'bg-rose-50 text-rose-700 dark:bg-rose-950/60 dark:text-rose-300',
  'Medical Store': 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300',
  'Diagnostic & Lab': 'bg-sky-50 text-sky-700 dark:bg-sky-950/60 dark:text-sky-300',
  'Emergency & Clinic': 'bg-amber-50 text-amber-700 dark:bg-amber-950/60 dark:text-amber-300',
};

export function PlaceCard({ place, isSelected = false, onShowOnMap }) {
  return (
    <Card
      className={cn(
        'flex flex-col justify-between gap-4 p-5 transition-all',
        isSelected && 'ring-2 ring-teal-500 border-teal-400 dark:border-teal-600',
      )}
    >
      <div className="space-y-3">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={cn(
                  'inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold',
                  CATEGORY_BADGES[place.category] || 'bg-slate-100 text-slate-700',
                )}
              >
                {place.category}
              </span>
              {place.rating !== null && place.rating !== undefined ? (
                <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2.5 py-0.5 text-xs font-bold text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
                  <Star className="h-3 w-3 fill-current" />
                  {Number(place.rating).toFixed(1)}
                  {place.review_count > 0 && (
                    <span className="font-normal">({place.review_count})</span>
                  )}
                </span>
              ) : (
                <span className="inline-flex rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                  {place.source}
                </span>
              )}
            </div>
            <h3 className="mt-2 text-base font-bold text-slate-900 dark:text-white">
              {place.name}
            </h3>
          </div>

          <div className="text-right shrink-0">
            <span className="inline-flex rounded-xl bg-teal-50 px-2.5 py-1 text-xs font-bold text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
              {place.distance_km} km
            </span>
          </div>
        </div>

        <div className="space-y-1.5 text-xs text-slate-600 dark:text-slate-300">
          <p className="flex items-start gap-2">
            <MapPin className="mt-0.5 h-3.5 w-3.5 shrink-0 text-slate-400" />
            <span>{place.address}</span>
          </p>
          <p className="flex items-center gap-2">
            <Clock className="h-3.5 w-3.5 shrink-0 text-teal-600 dark:text-teal-400" />
            <span
              className={cn(
                'font-semibold',
                place.is_open_at_selected_time
                  ? 'text-emerald-700 dark:text-emerald-400'
                  : 'text-rose-600 dark:text-rose-400',
              )}
            >
              {place.opening_hours_label}
            </span>
          </p>
          <p className="flex items-center gap-2">
            <Tag className="h-3.5 w-3.5 shrink-0 text-slate-400" />
            <span>
              <strong>{place.price_tier}</strong> ({place.consultation_estimate})
            </span>
          </p>
          <p className="flex items-center gap-2">
            <Users className="h-3.5 w-3.5 shrink-0 text-slate-400" />
            <span>Suitable for: {place.patient_types.join(', ')}</span>
          </p>
          {place.phone && (
            <p className="flex items-center gap-2">
              <Phone className="h-3.5 w-3.5 shrink-0 text-slate-400" />
              <span>{place.phone}</span>
            </p>
          )}
        </div>

        <div className="flex flex-wrap gap-1.5 pt-1">
          {place.diseases.map((disease) => (
            <span
              key={disease}
              className="inline-flex rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300"
            >
              {disease}
            </span>
          ))}
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 dark:border-slate-800">
        <Button type="button" variant="outline" size="sm" onClick={() => onShowOnMap(place.id)}>
          <Navigation className="h-3.5 w-3.5" />
          Show on Map
        </Button>

        <a
          href={place.google_maps_url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex min-h-9 items-center gap-1.5 rounded-xl bg-teal-600 px-3 text-xs font-semibold text-white hover:bg-teal-700"
        >
          Directions
          <ExternalLink className="h-3.5 w-3.5" />
        </a>
      </div>
    </Card>
  );
}
