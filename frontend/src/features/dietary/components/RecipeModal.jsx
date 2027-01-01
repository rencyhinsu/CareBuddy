import { useState } from 'react';
import {
  CheckSquare,
  ChefHat,
  Clock,
  Flame,
  Heart,
  HeartPulse,
  Sparkles,
  Square,
  Users,
  X,
} from 'lucide-react';

import { Button } from '../../../components/ui/Button';
import { cn } from '../../../utils/cn';
import { DietVoicePodcastBar } from './DietVoicePodcastBar';

export function RecipeModal({
  meal,
  activePlan = null,
  isLiked = false,
  onToggleLike,
  onClose,
}) {
  const [checkedItems, setCheckedItems] = useState({});

  if (!meal) return null;

  function toggleIngredient(idx) {
    setCheckedItems((prev) => ({ ...prev, [idx]: !prev[idx] }));
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="recipe-modal-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-3 backdrop-blur-xs sm:p-5"
    >
      <div className="flex max-h-[90vh] w-full max-w-2xl flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl dark:border-slate-800 dark:bg-slate-900">
        {/* Header */}
        <div className="flex items-start justify-between gap-3 border-b border-slate-200 bg-gradient-to-r from-teal-700 to-teal-600 px-5 py-4 text-white dark:border-slate-800 dark:from-teal-900 dark:to-teal-800">
          <div className="space-y-1">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-2.5 py-0.5 text-[11px] font-semibold">
              <ChefHat className="h-3.5 w-3.5" />
              {meal.meal_slot} Recipe
            </span>
            <h2 id="recipe-modal-title" className="text-lg font-bold sm:text-xl">
              {meal.title}
            </h2>
            <p className="text-xs text-teal-50/90">{meal.short_description}</p>
          </div>

          <div className="flex items-center gap-1.5 shrink-0">
            {onToggleLike && (
              <button
                type="button"
                onClick={() => onToggleLike(meal)}
                aria-label={isLiked ? 'Unlike recipe' : 'Like recipe to save'}
                title={isLiked ? 'Saved in Liked Recipes' : 'Save to Liked Recipes'}
                className={cn(
                  'inline-flex items-center gap-1 rounded-xl px-2.5 py-1.5 text-xs font-bold transition-colors cursor-pointer',
                  isLiked
                    ? 'bg-rose-500 text-white hover:bg-rose-600'
                    : 'bg-white/15 text-white hover:bg-white/25',
                )}
              >
                <Heart className={cn('h-4 w-4', isLiked && 'fill-white')} />
                {isLiked ? 'Liked' : 'Like'}
              </button>
            )}
            <button
              type="button"
              onClick={onClose}
              aria-label="Close recipe modal"
              className="rounded-xl p-1.5 text-white/80 hover:bg-white/15 hover:text-white cursor-pointer"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
        </div>

        {/* Scrollable Content */}
        <div className="space-y-5 overflow-y-auto p-5 text-sm">
          {/* Interactive Cooking Podcast & Voice AI */}
          <DietVoicePodcastBar plan={activePlan} recipe={meal} compact />

          {/* Quick Nutrition & Time Strip */}
          <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
            <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800/60">
              <p className="flex items-center gap-1 text-[11px] font-medium text-slate-500 dark:text-slate-400">
                <Clock className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
                Total Time
              </p>
              <p className="mt-0.5 font-bold text-slate-900 dark:text-white">
                {meal.prep_time_mins + meal.cook_time_mins} mins
              </p>
              <p className="text-[10px] text-slate-500 dark:text-slate-400">
                Prep {meal.prep_time_mins}m • Cook {meal.cook_time_mins}m
              </p>
            </div>

            <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800/60">
              <p className="flex items-center gap-1 text-[11px] font-medium text-slate-500 dark:text-slate-400">
                <Flame className="h-3.5 w-3.5 text-amber-500" />
                Calories
              </p>
              <p className="mt-0.5 font-bold text-slate-900 dark:text-white">
                {meal.calories_kcal} kcal
              </p>
              <p className="text-[10px] text-slate-500 dark:text-slate-400">per serving</p>
            </div>

            <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800/60">
              <p className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
                Protein / Fiber
              </p>
              <p className="mt-0.5 font-bold text-slate-900 dark:text-white">
                {meal.protein_g}g P • {meal.fiber_g}g F
              </p>
              <p className="text-[10px] text-slate-500 dark:text-slate-400">
                Carbs: {meal.carbs_g}g
              </p>
            </div>

            <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800/60">
              <p className="flex items-center gap-1 text-[11px] font-medium text-slate-500 dark:text-slate-400">
                <Users className="h-3.5 w-3.5 text-indigo-500" />
                Yield
              </p>
              <p className="mt-0.5 font-bold text-slate-900 dark:text-white">
                {meal.servings} {meal.servings === 1 ? 'serving' : 'servings'}
              </p>
              <p className="text-[10px] text-slate-500 dark:text-slate-400">portion controlled</p>
            </div>
          </div>

          {/* Clinical Note */}
          <div className="rounded-xl border border-teal-200 bg-teal-50/70 p-3.5 text-xs text-teal-950 dark:border-teal-900 dark:bg-teal-950/40 dark:text-teal-200">
            <p className="flex items-center gap-1.5 font-bold">
              <HeartPulse className="h-4 w-4 shrink-0 text-teal-700 dark:text-teal-400" />
              Why it fits your plan
            </p>
            <p className="mt-1 leading-relaxed">{meal.why_recommended}</p>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {meal.tags.map((tag) => (
                <span
                  key={tag}
                  className="rounded-full bg-white px-2.5 py-0.5 text-[11px] font-semibold text-teal-800 dark:bg-slate-900 dark:text-teal-300"
                >
                  {tag}
                </span>
              ))}
            </div>
          </div>

          {/* Ingredients Checklist */}
          <div>
            <h3 className="mb-2.5 text-sm font-bold text-slate-900 dark:text-white">
              Ingredients ({meal.ingredients.length})
            </h3>
            <ul className="space-y-1.5">
              {meal.ingredients.map((item, idx) => {
                const done = Boolean(checkedItems[idx]);
                return (
                  <li key={item}>
                    <button
                      type="button"
                      onClick={() => toggleIngredient(idx)}
                      className="flex w-full items-start gap-2.5 rounded-xl border border-slate-200 px-3 py-2 text-left text-xs transition-colors hover:bg-slate-50 cursor-pointer dark:border-slate-800 dark:hover:bg-slate-800/50"
                    >
                      {done ? (
                        <CheckSquare className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
                      ) : (
                        <Square className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
                      )}
                      <span
                        className={
                          done
                            ? 'line-through text-slate-400 dark:text-slate-500'
                            : 'text-slate-800 dark:text-slate-200'
                        }
                      >
                        {item}
                      </span>
                    </button>
                  </li>
                );
              })}
            </ul>
          </div>

          {/* Step-by-Step Cooking Instructions */}
          <div>
            <h3 className="mb-2.5 text-sm font-bold text-slate-900 dark:text-white">
              Step-by-Step Recipe
            </h3>
            <ol className="space-y-2.5">
              {meal.steps.map((step, idx) => (
                <li
                  key={step}
                  className="flex items-start gap-3 rounded-xl bg-slate-50 p-3 text-xs leading-relaxed text-slate-800 dark:bg-slate-800/50 dark:text-slate-200"
                >
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-600 text-[11px] font-bold text-white">
                    {idx + 1}
                  </span>
                  <span className="pt-0.5">{step}</span>
                </li>
              ))}
            </ol>
          </div>

          {/* Nutrition Tip */}
          {meal.nutrition_tip && (
            <div className="flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50/70 p-3.5 text-xs text-amber-950 dark:border-amber-900/60 dark:bg-amber-950/30 dark:text-amber-200">
              <Sparkles className="mt-0.5 h-4 w-4 shrink-0 text-amber-600 dark:text-amber-400" />
              <div>
                <span className="font-bold">Nutritionist Tip: </span>
                {meal.nutrition_tip}
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex justify-end border-t border-slate-200 bg-slate-50 px-5 py-3 dark:border-slate-800 dark:bg-slate-900">
          <Button type="button" variant="primary" size="sm" onClick={onClose}>
            Done Reading Recipe
          </Button>
        </div>
      </div>
    </div>
  );
}
