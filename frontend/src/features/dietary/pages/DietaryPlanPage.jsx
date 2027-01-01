import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  AlertCircle,
  BookOpen,
  Check,
  ChefHat,
  Clock,
  Droplets,
  Flame,
  Heart,
  PlusCircle,
  ShieldCheck,
  Sparkles,
  Trash2,
  User,
  Users,
  Utensils,
} from 'lucide-react';

import { useAuthStore } from '../../../app/authStore';
import { Button } from '../../../components/ui/Button';
import { Card } from '../../../components/ui/Card';
import { cn } from '../../../utils/cn';
import { getApiErrorMessage } from '../../../utils/errors';
import { listProfiles } from '../../family/api/familyApi';
import {
  deleteDietaryPlan,
  generateDietaryPlan,
  getDietaryOverview,
  toggleLikedRecipe,
} from '../api/dietaryApi';
import { DietVoicePodcastBar } from '../components/DietVoicePodcastBar';
import { RecipeModal } from '../components/RecipeModal';

function parseCsvTags(text) {
  return (text || '')
    .split(/[,;/\n]+/)
    .map((s) => s.trim())
    .filter((s) => s && !['none', 'na', 'n/a', 'nil'].includes(s.toLowerCase()));
}

export function DietaryPlanPage() {
  const queryClient = useQueryClient();
  const storeProfiles = useAuthStore((state) => state.profiles);
  const setStoreProfiles = useAuthStore((state) => state.setProfiles);

  const { data: profiles = storeProfiles } = useQuery({
    queryKey: ['profiles'],
    queryFn: async () => {
      const items = await listProfiles();
      setStoreProfiles(items);
      return items;
    },
  });

  const { data: overview, isLoading, isError, error } = useQuery({
    queryKey: ['dietary-overview'],
    queryFn: getDietaryOverview,
  });

  const plans = overview?.plans || [];
  const likedRecipes = overview?.liked_recipes || [];
  const likedIds = new Set(likedRecipes.map((item) => item.recipe_id));
  const options = overview?.options;

  // Questionnaire form state
  const [showForm, setShowForm] = useState(true);
  const [showLikedPanel, setShowLikedPanel] = useState(false);
  const [planScope, setPlanScope] = useState('member'); // 'member' | 'general'
  const [selectedProfileId, setSelectedProfileId] = useState('');
  const [customTargetName, setCustomTargetName] = useState('');
  const [foodPreference, setFoodPreference] = useState('vegetarian');
  const [cuisineStyle, setCuisineStyle] = useState('Indian Home-Style');
  const [healthGoal, setHealthGoal] = useState('Balanced Family Wellness');
  const [selectedAllergies, setSelectedAllergies] = useState([]);
  const [customAllergies, setCustomAllergies] = useState('');
  const [selectedConditions, setSelectedConditions] = useState([]);
  const [customConditions, setCustomConditions] = useState('');
  const [additionalNotes, setAdditionalNotes] = useState('');
  const [formError, setFormError] = useState('');

  // Active plan + clicked recipe + meal category filter + user picks per slot
  const [selectedPlanId, setSelectedPlanId] = useState(null);
  const [activeMealRecipe, setActiveMealRecipe] = useState(null);
  const [activeSlotFilter, setActiveSlotFilter] = useState('All');
  const [pickedMealsBySlot, setPickedMealsBySlot] = useState({});

  const activePlan = plans.find((p) => p.id === selectedPlanId) || plans[0] || null;
  const shouldShowForm = showForm || plans.length === 0;

  const generateMutation = useMutation({
    mutationFn: generateDietaryPlan,
    onSuccess: async (created) => {
      queryClient.setQueryData(['dietary-overview'], (prev) => {
        if (!prev) {
          return { plans: [created], options: null };
        }
        const remaining = (prev.plans || []).filter((p) => p.id !== created.id);
        return { ...prev, plans: [created, ...remaining] };
      });
      setSelectedPlanId(created.id);
      setShowForm(false);
      await queryClient.invalidateQueries({ queryKey: ['dietary-overview'] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: deleteDietaryPlan,
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['dietary-overview'] });
      setSelectedPlanId(null);
    },
  });

  const likeMutation = useMutation({
    mutationFn: toggleLikedRecipe,
    onSuccess: (res) => {
      queryClient.setQueryData(['dietary-overview'], (prev) => {
        if (!prev) return prev;
        return { ...prev, liked_recipes: res.liked_recipes || [] };
      });
    },
  });

  function handleToggleLike(meal) {
    likeMutation.mutate(meal);
  }

  function applyProfileDefaults(profileId) {
    setSelectedProfileId(profileId);
    const prof = profiles.find((p) => p.id === profileId);
    if (!prof) return;
    setCustomAllergies(prof.allergies_summary || '');
    setCustomConditions(prof.chronic_conditions || '');
  }

  function handleImportAllFamilyMedical() {
    const allergySet = new Set();
    const condSet = new Set();
    for (const p of profiles) {
      parseCsvTags(p.allergies_summary).forEach((item) => allergySet.add(item));
      parseCsvTags(p.chronic_conditions).forEach((item) => condSet.add(item));
    }
    setCustomAllergies(Array.from(allergySet).join(', '));
    setCustomConditions(Array.from(condSet).join(', '));
  }

  function toggleChip(list, setList, value) {
    setList((prev) =>
      prev.includes(value) ? prev.filter((item) => item !== value) : [...prev, value],
    );
  }

  async function handleGenerateSubmit(e) {
    e.preventDefault();
    setFormError('');

    const combinedAllergies = [...selectedAllergies, ...parseCsvTags(customAllergies)];
    const combinedConditions = [...selectedConditions, ...parseCsvTags(customConditions)];

    try {
      await generateMutation.mutateAsync({
        plan_scope: planScope,
        care_profile_id: planScope === 'member' && selectedProfileId ? selectedProfileId : null,
        custom_target_name:
          planScope === 'member' && !selectedProfileId && customTargetName.trim()
            ? customTargetName.trim()
            : null,
        food_preference: foodPreference,
        cuisine_style: cuisineStyle,
        health_goal: healthGoal,
        allergies: combinedAllergies,
        conditions: combinedConditions,
        additional_notes: additionalNotes.trim() || null,
      });
    } catch (err) {
      setFormError(getApiErrorMessage(err, 'Unable to generate dietary plan.'));
    }
  }

  function handlePickMealForSlot(meal) {
    setPickedMealsBySlot((prev) => ({
      ...prev,
      [meal.meal_slot]: prev[meal.meal_slot]?.id === meal.id ? null : meal,
    }));
  }

  const slotOrder = ['Breakfast', 'Lunch', 'Evening Snack', 'Dinner', 'Wellness Drink'];
  const groupedMeals = activePlan
    ? slotOrder
        .map((slot) => ({
          slot,
          items: (activePlan.meal_items || []).filter((m) => m.meal_slot === slot),
        }))
        .filter((group) => group.items.length > 0)
    : [];
  const visibleGroups =
    activeSlotFilter === 'All'
      ? groupedMeals
      : groupedMeals.filter((g) => g.slot === activeSlotFilter);
  const pickedList = slotOrder
    .map((slot) => pickedMealsBySlot[slot])
    .filter(Boolean);
  const selectClass =
    'min-h-10 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs sm:text-sm text-slate-800 focus:border-teal-600 focus:outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100';

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <Card className="bg-gradient-to-r from-teal-700 to-teal-600 p-5 text-white border-0 dark:from-teal-900 dark:to-teal-800">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold text-teal-50">
              <Utensils className="h-3.5 w-3.5" />
              Family Mode • Personal &amp; Family Dietary Plan
            </div>
            <h1 className="mt-2.5 text-xl font-bold sm:text-2xl">
              Personalized Dietary Plan &amp; Healthy Recipes
            </h1>
            <p className="mt-1 max-w-2xl text-xs sm:text-sm text-teal-50/90">
              Answer a few quick questions for one specific person or your whole family. We match
              meals around allergies and diseases—click any dish to view its step-by-step recipe.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setShowLikedPanel((v) => !v)}
              title="Revisit your liked recipes"
              aria-label="Toggle liked recipes"
              className={cn(
                'inline-flex items-center gap-1.5 rounded-xl border px-3 py-2 text-xs font-bold transition-all cursor-pointer',
                showLikedPanel
                  ? 'border-rose-300 bg-rose-500 text-white'
                  : 'border-white/30 bg-white/15 text-white hover:bg-white/25',
              )}
            >
              <Heart className={cn('h-4 w-4', likedRecipes.length > 0 && 'fill-rose-400 text-rose-100')} />
              <span>Liked ({likedRecipes.length})</span>
            </button>

            {plans.length > 0 && (
              <Button
                type="button"
                variant="secondary"
                size="md"
                onClick={() => setShowForm((v) => !v)}
                className="bg-white text-teal-800 hover:bg-teal-50 border-0"
              >
                <PlusCircle className="h-4 w-4" />
                {shouldShowForm ? 'Hide Questionnaire' : 'Create Another Plan'}
              </Button>
            )}
          </div>
        </div>
      </Card>

      {/* Liked Recipes Revisit Drawer */}
      {showLikedPanel && (
        <Card className="border-rose-200 bg-rose-50/40 p-5 dark:border-rose-900/60 dark:bg-rose-950/20">
          <div className="mb-3 flex items-center justify-between gap-2">
            <h2 className="flex items-center gap-2 text-base font-bold text-slate-900 dark:text-white">
              <Heart className="h-4 w-4 fill-rose-500 text-rose-500" />
              My Liked Recipes ({likedRecipes.length})
            </h2>
            <button
              type="button"
              onClick={() => setShowLikedPanel(false)}
              className="text-xs font-semibold text-slate-500 hover:underline dark:text-slate-300 cursor-pointer"
            >
              Close
            </button>
          </div>

          {likedRecipes.length === 0 ? (
            <p className="text-xs text-slate-600 dark:text-slate-300">
              Tap the small heart icon on any meal card or inside a recipe to save it here for
              quick revisiting.
            </p>
          ) : (
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {likedRecipes.map((entry) => (
                <div
                  key={entry.id}
                  onClick={() => setActiveMealRecipe(entry.recipe)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      setActiveMealRecipe(entry.recipe);
                    }
                  }}
                  className="flex flex-col justify-between gap-2 rounded-xl border border-slate-200 bg-white p-3.5 text-left transition-all hover:border-teal-500 cursor-pointer dark:border-slate-800 dark:bg-slate-900"
                >
                  <div className="flex items-start justify-between gap-2">
                    <span className="rounded-full bg-teal-50 px-2 py-0.5 text-[10px] font-bold text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
                      {entry.meal_slot}
                    </span>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleToggleLike(entry.recipe);
                      }}
                      aria-label={`Remove ${entry.title} from liked recipes`}
                      className="rounded-lg p-1 text-rose-500 hover:bg-rose-50 dark:hover:bg-rose-950/40 cursor-pointer"
                    >
                      <Heart className="h-4 w-4 fill-rose-500" />
                    </button>
                  </div>
                  <p className="text-sm font-bold text-slate-900 dark:text-white">{entry.title}</p>
                  <span className="text-[11px] font-semibold text-teal-700 dark:text-teal-400">
                    Open Recipe &amp; Voice Podcast &rarr;
                  </span>
                </div>
              ))}
            </div>
          )}
        </Card>
      )}

      {/* Dietary Questionnaire */}
      {shouldShowForm && (
        <Card className="p-5 sm:p-6">
          <div className="mb-5 border-b border-slate-200 pb-4 dark:border-slate-800">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              Build Your Dietary Plan
            </h2>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
              Tell us who this plan is for, food preferences, allergies, diseases, and extra notes.
            </p>
          </div>

          <form onSubmit={handleGenerateSubmit} className="space-y-6">
            {formError && (
              <div className="flex items-start gap-2 rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs font-medium text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{formError}</span>
              </div>
            )}

            {/* Question 1: General for everyone vs Specific Person */}
            <div className="space-y-3">
              <label className="block text-sm font-bold text-slate-900 dark:text-white">
                1. Who is this dietary plan for?
              </label>
              <div className="grid gap-3 sm:grid-cols-2">
                <button
                  type="button"
                  onClick={() => setPlanScope('member')}
                  className={cn(
                    'flex items-start gap-3 rounded-xl border p-3.5 text-left transition-all cursor-pointer',
                    planScope === 'member'
                      ? 'border-teal-600 bg-teal-50/70 ring-2 ring-teal-100 dark:border-teal-500 dark:bg-teal-950/40 dark:ring-teal-900/40'
                      : 'border-slate-200 hover:border-slate-300 dark:border-slate-700 dark:hover:border-slate-600',
                  )}
                >
                  <User className="mt-0.5 h-5 w-5 shrink-0 text-teal-600 dark:text-teal-400" />
                  <div>
                    <p className="text-sm font-bold text-slate-900 dark:text-white">
                      Specific Family Member / Person
                    </p>
                    <p className="mt-0.5 text-xs text-slate-600 dark:text-slate-300">
                      Tailored for one person (auto-reads their saved allergies &amp; diseases).
                    </p>
                  </div>
                </button>

                <button
                  type="button"
                  onClick={() => setPlanScope('general')}
                  className={cn(
                    'flex items-start gap-3 rounded-xl border p-3.5 text-left transition-all cursor-pointer',
                    planScope === 'general'
                      ? 'border-teal-600 bg-teal-50/70 ring-2 ring-teal-100 dark:border-teal-500 dark:bg-teal-950/40 dark:ring-teal-900/40'
                      : 'border-slate-200 hover:border-slate-300 dark:border-slate-700 dark:hover:border-slate-600',
                  )}
                >
                  <Users className="mt-0.5 h-5 w-5 shrink-0 text-indigo-600 dark:text-indigo-400" />
                  <div>
                    <p className="text-sm font-bold text-slate-900 dark:text-white">
                      General Plan (For Every Family Member)
                    </p>
                    <p className="mt-0.5 text-xs text-slate-600 dark:text-slate-300">
                      One shared home-cooked daily plan safe for everyone at the table.
                    </p>
                  </div>
                </button>
              </div>

              {planScope === 'member' ? (
                <div className="grid gap-3 pt-1 sm:grid-cols-2">
                  <div>
                    <label
                      htmlFor="diet-member-select"
                      className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300"
                    >
                      Select Family Member (Optional)
                    </label>
                    <select
                      id="diet-member-select"
                      value={selectedProfileId}
                      onChange={(e) => applyProfileDefaults(e.target.value)}
                      className={selectClass}
                    >
                      <option value="">Myself / Custom Person</option>
                      {profiles.map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.full_name || p.relationship_label}
                          {p.relationship_label && p.full_name
                            ? ` (${p.relationship_label})`
                            : ''}
                          {p.age_years !== null && p.age_years !== undefined
                            ? ` • ${p.age_years} yrs`
                            : ''}
                        </option>
                      ))}
                    </select>
                  </div>

                  {!selectedProfileId && (
                    <div>
                      <label
                        htmlFor="diet-custom-person"
                        className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300"
                      >
                        Person&apos;s Name / Label (Optional)
                      </label>
                      <input
                        id="diet-custom-person"
                        type="text"
                        value={customTargetName}
                        onChange={(e) => setCustomTargetName(e.target.value)}
                        placeholder="e.g., Mom, Aarav, Myself"
                        className={selectClass}
                      />
                    </div>
                  )}
                </div>
              ) : (
                profiles.length > 0 && (
                  <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-indigo-50/70 px-3.5 py-2.5 text-xs text-indigo-950 dark:bg-indigo-950/30 dark:text-indigo-200">
                    <span>
                      Have allergies or diseases saved on Family Profiles? Include them across this
                      shared family plan:
                    </span>
                    <button
                      type="button"
                      onClick={handleImportAllFamilyMedical}
                      className="font-bold text-indigo-700 underline hover:text-indigo-900 dark:text-indigo-300 cursor-pointer"
                    >
                      Import All Family Allergies &amp; Conditions
                    </button>
                  </div>
                )
              )}
            </div>

            {/* Question 2: Food Type, Cuisine & Goal */}
            <div className="space-y-3">
              <label className="block text-sm font-bold text-slate-900 dark:text-white">
                2. What type of food do you prefer?
              </label>

              <div className="flex flex-wrap gap-2">
                {(
                  options?.food_preferences || [
                    { value: 'vegetarian', label: 'Vegetarian' },
                    { value: 'jain', label: 'Jain / Sattvic (No Root Veg)' },
                    { value: 'eggetarian', label: 'Eggetarian (Veg + Eggs)' },
                    { value: 'non_vegetarian', label: 'Non-Vegetarian' },
                    { value: 'vegan', label: 'Vegan (Plant-Only, No Dairy)' },
                  ]
                ).map((pref) => {
                  const active = foodPreference === pref.value;
                  return (
                    <button
                      key={pref.value}
                      type="button"
                      onClick={() => setFoodPreference(pref.value)}
                      className={cn(
                        'inline-flex items-center gap-1.5 rounded-full border px-3.5 py-1.5 text-xs font-semibold transition-colors cursor-pointer',
                        active
                          ? 'border-teal-600 bg-teal-600 text-white'
                          : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200',
                      )}
                    >
                      {active && <Check className="h-3.5 w-3.5" />}
                      {pref.label}
                    </button>
                  );
                })}
              </div>

              <div className="grid gap-3 pt-1 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="diet-cuisine"
                    className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300"
                  >
                    Preferred Cuisine Style
                  </label>
                  <select
                    id="diet-cuisine"
                    value={cuisineStyle}
                    onChange={(e) => setCuisineStyle(e.target.value)}
                    className={selectClass}
                  >
                    {(
                      options?.cuisine_styles || [
                        'Indian Home-Style',
                        'North Indian',
                        'South Indian',
                        'Gujarati',
                        'Balanced Mixed',
                      ]
                    ).map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label
                    htmlFor="diet-goal"
                    className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300"
                  >
                    Primary Health Goal
                  </label>
                  <select
                    id="diet-goal"
                    value={healthGoal}
                    onChange={(e) => setHealthGoal(e.target.value)}
                    className={selectClass}
                  >
                    {(
                      options?.health_goals || [
                        'Balanced Family Wellness',
                        'Diabetes / Blood Sugar Care',
                        'Heart & BP Control',
                        'Weight Management',
                        'Recovery & Immunity',
                        'Senior Easy Digestion',
                        'Kids Growth & Energy',
                      ]
                    ).map((g) => (
                      <option key={g} value={g}>
                        {g}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
            </div>

            {/* Question 3: Allergies */}
            <div className="space-y-2.5">
              <label className="block text-sm font-bold text-slate-900 dark:text-white">
                3. Any food allergies or restrictions?
              </label>
              <div className="flex flex-wrap gap-2">
                {(
                  options?.common_allergies || [
                    'Peanuts / Tree Nuts',
                    'Dairy / Lactose',
                    'Gluten / Wheat',
                    'Soy / Tofu',
                    'Eggs',
                    'Seafood / Fish',
                  ]
                ).map((item) => {
                  const active = selectedAllergies.includes(item);
                  return (
                    <button
                      key={item}
                      type="button"
                      onClick={() => toggleChip(selectedAllergies, setSelectedAllergies, item)}
                      className={cn(
                        'rounded-full border px-3 py-1 text-xs font-medium transition-colors cursor-pointer',
                        active
                          ? 'border-rose-500 bg-rose-50 text-rose-800 dark:border-rose-500 dark:bg-rose-950/60 dark:text-rose-200'
                          : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300',
                      )}
                    >
                      {active ? `Avoid: ${item}` : item}
                    </button>
                  );
                })}
              </div>
              <input
                type="text"
                value={customAllergies}
                onChange={(e) => setCustomAllergies(e.target.value)}
                placeholder="Any other allergies? (comma-separated, e.g., spinach, sesame, mushroom)"
                className={selectClass}
              />
            </div>

            {/* Question 4: Diseases / Medical Conditions */}
            <div className="space-y-2.5">
              <label className="block text-sm font-bold text-slate-900 dark:text-white">
                4. Existing diseases or medical conditions to consider?
              </label>
              <div className="flex flex-wrap gap-2">
                {(
                  options?.common_conditions || [
                    'Diabetes',
                    'High BP',
                    'High Cholesterol',
                    'Thyroid',
                    'Acid Reflux',
                    'PCOS',
                    'Anemia',
                    'Kidney Care',
                  ]
                ).map((cond) => {
                  const active = selectedConditions.includes(cond);
                  return (
                    <button
                      key={cond}
                      type="button"
                      onClick={() => toggleChip(selectedConditions, setSelectedConditions, cond)}
                      className={cn(
                        'rounded-full border px-3 py-1 text-xs font-medium transition-colors cursor-pointer',
                        active
                          ? 'border-teal-600 bg-teal-50 text-teal-800 dark:border-teal-500 dark:bg-teal-950/60 dark:text-teal-200'
                          : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300',
                      )}
                    >
                      {active && '✓ '}
                      {cond}
                    </button>
                  );
                })}
              </div>
              <input
                type="text"
                value={customConditions}
                onChange={(e) => setCustomConditions(e.target.value)}
                placeholder="Any other condition? (comma-separated, e.g., uric acid, fatty liver)"
                className={selectClass}
              />
            </div>

            {/* Question 5: Additional Information */}
            <div className="space-y-2">
              <label
                htmlFor="diet-additional-notes"
                className="block text-sm font-bold text-slate-900 dark:text-white"
              >
                5. Any other additional preferences or information?
              </label>
              <textarea
                id="diet-additional-notes"
                rows={2}
                value={additionalNotes}
                onChange={(e) => setAdditionalNotes(e.target.value)}
                placeholder="e.g., Soft food for senior member, quick 20-min tiffin recipes, extra protein, low spice..."
                className={cn(selectClass, 'min-h-[68px] py-2.5')}
              />
            </div>

            <div className="flex flex-wrap items-center justify-end gap-3 border-t border-slate-200 pt-4 dark:border-slate-800">
              {plans.length > 0 && (
                <Button type="button" variant="outline" onClick={() => setShowForm(false)}>
                  Cancel
                </Button>
              )}
              <Button type="submit" disabled={generateMutation.isPending}>
                <Sparkles className="h-4 w-4" />
                {generateMutation.isPending
                  ? 'Building Dietary Plan...'
                  : 'Generate Dietary Plan & Recipes'}
              </Button>
            </div>
          </form>
        </Card>
      )}

      {/* Saved Dietary Plans + Active Plan View */}
      {isLoading ? (
        <Card className="p-8 text-center text-sm text-slate-500 dark:text-slate-400">
          Loading your dietary plans...
        </Card>
      ) : isError ? (
        <Card className="border-rose-200 bg-rose-50 p-5 text-sm font-medium text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">
          {getApiErrorMessage(error, 'Unable to load dietary plans.')}
        </Card>
      ) : activePlan ? (
        <div className="space-y-5">
          {/* Plan Switcher Pills */}
          {plans.length > 1 && (
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">
                Saved Plans:
              </span>
              {plans.map((p) => {
                const isSelected = p.id === activePlan.id;
                return (
                  <button
                    key={p.id}
                    type="button"
                    onClick={() => setSelectedPlanId(p.id)}
                    className={cn(
                      'inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-semibold transition-all cursor-pointer',
                      isSelected
                        ? 'border-teal-600 bg-teal-600 text-white'
                        : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200',
                    )}
                  >
                    {p.plan_scope === 'general' ? (
                      <Users className="h-3.5 w-3.5" />
                    ) : (
                      <User className="h-3.5 w-3.5" />
                    )}
                    {p.target_label}
                  </button>
                );
              })}
            </div>
          )}

          {/* Active Plan Overview Card */}
          <Card className="p-5 sm:p-6">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <span
                    className={cn(
                      'inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-semibold',
                      activePlan.plan_scope === 'general'
                        ? 'bg-indigo-50 text-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-300'
                        : 'bg-teal-50 text-teal-800 dark:bg-teal-950/60 dark:text-teal-300',
                    )}
                  >
                    {activePlan.plan_scope === 'general' ? (
                      <Users className="h-3 w-3" />
                    ) : (
                      <User className="h-3 w-3" />
                    )}
                    {activePlan.plan_scope === 'general'
                      ? 'General Family Plan'
                      : 'Specific Person Plan'}
                  </span>
                  <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-semibold capitalize text-slate-700 dark:bg-slate-800 dark:text-slate-200">
                    {activePlan.food_preference.replace('_', ' ')} • {activePlan.cuisine_style}
                  </span>
                  {activePlan.ai_personalized ? (
                    <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
                      <Sparkles className="h-3 w-3" />
                      AI Generated Plan
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-semibold text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                      Clinical Recipe Catalog
                    </span>
                  )}
                </div>

                <h2 className="text-lg font-bold text-slate-900 sm:text-xl dark:text-white">
                  {activePlan.target_label} — {activePlan.health_goal}
                </h2>
                <p className="text-xs leading-relaxed text-slate-600 sm:text-sm dark:text-slate-300">
                  {activePlan.plan_summary}
                </p>
              </div>

              <button
                type="button"
                onClick={() => deleteMutation.mutate(activePlan.id)}
                disabled={deleteMutation.isPending}
                aria-label="Delete this dietary plan"
                title="Delete dietary plan"
                className="inline-flex items-center gap-1 rounded-xl border border-rose-200 px-3 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-50 dark:border-rose-900 dark:text-rose-300 dark:hover:bg-rose-950/40 cursor-pointer"
              >
                <Trash2 className="h-3.5 w-3.5" />
                Delete
              </button>
            </div>

            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              <div className="rounded-xl bg-slate-50 p-3.5 text-xs dark:bg-slate-800/50">
                <p className="flex items-center gap-1.5 font-bold text-slate-900 dark:text-white">
                  <Flame className="h-4 w-4 text-amber-500" />
                  Daily Target &amp; Safety Filters
                </p>
                <p className="mt-1 font-semibold text-teal-700 dark:text-teal-400">
                  {activePlan.daily_calories_target}
                </p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {activePlan.allergies.map((a) => (
                    <span
                      key={a}
                      className="inline-flex items-center gap-1 rounded-full bg-rose-50 px-2.5 py-0.5 text-[11px] font-semibold text-rose-800 dark:bg-rose-950/60 dark:text-rose-200"
                    >
                      <ShieldCheck className="h-3 w-3" />
                      Allergy Safe (No {a})
                    </span>
                  ))}
                  {activePlan.conditions.map((c) => (
                    <span
                      key={c}
                      className="rounded-full bg-teal-50 px-2.5 py-0.5 text-[11px] font-semibold text-teal-800 dark:bg-teal-950/60 dark:text-teal-200"
                    >
                      For: {c}
                    </span>
                  ))}
                </div>
              </div>

              <div className="rounded-xl bg-sky-50/70 p-3.5 text-xs text-sky-950 dark:bg-sky-950/30 dark:text-sky-200">
                <p className="flex items-center gap-1.5 font-bold">
                  <Droplets className="h-4 w-4 text-sky-600 dark:text-sky-400" />
                  Hydration &amp; Daily Guidance
                </p>
                <p className="mt-1 leading-relaxed">{activePlan.hydration_tip}</p>
                {activePlan.additional_notes && (
                  <p className="mt-1.5 text-[11px] opacity-85">
                    <strong>Notes considered:</strong> {activePlan.additional_notes}
                  </p>
                )}
              </div>
            </div>
          </Card>

          {/* Personal Diet AI Voice Podcast Assistant */}
          <DietVoicePodcastBar plan={activePlan} />

          {/* Meal Options Grouped by Category (3+ choices per meal) */}
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="flex items-center gap-2 text-base font-bold text-slate-900 dark:text-white">
                <ChefHat className="h-5 w-5 text-teal-600 dark:text-teal-400" />
                Choose Your Meals ({activePlan.meal_items.length} AI Options)
              </h3>
              <span className="text-xs font-medium text-teal-700 dark:text-teal-400">
                Select 1 option per meal, tap ♥ to save, or click a dish for recipe &amp; voice
                podcast
              </span>
            </div>

            {/* Category Filter Tabs */}
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => setActiveSlotFilter('All')}
                className={cn(
                  'rounded-full border px-3 py-1 text-xs font-semibold transition-colors cursor-pointer',
                  activeSlotFilter === 'All'
                    ? 'border-teal-600 bg-teal-600 text-white'
                    : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200',
                )}
              >
                All Categories ({activePlan.meal_items.length})
              </button>
              {groupedMeals.map(({ slot, items }) => (
                <button
                  key={slot}
                  type="button"
                  onClick={() => setActiveSlotFilter(slot)}
                  className={cn(
                    'rounded-full border px-3 py-1 text-xs font-semibold transition-colors cursor-pointer',
                    activeSlotFilter === slot
                      ? 'border-teal-600 bg-teal-600 text-white'
                      : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200',
                  )}
                >
                  {slot} ({items.length})
                </button>
              ))}
            </div>

            {/* Today's User-Selected Menu Summary */}
            {pickedList.length > 0 && (
              <Card className="border-emerald-200 bg-emerald-50/70 p-4 dark:border-emerald-900 dark:bg-emerald-950/30">
                <p className="text-xs font-bold text-emerald-900 dark:text-emerald-200">
                  Today&apos;s Picked Menu ({pickedList.length} selected):
                </p>
                <div className="mt-2 flex flex-wrap gap-2">
                  {pickedList.map((m) => (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => setActiveMealRecipe(m)}
                      className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1 text-xs font-semibold text-emerald-900 shadow-2xs hover:bg-emerald-100 cursor-pointer dark:bg-slate-900 dark:text-emerald-200"
                    >
                      <Check className="h-3.5 w-3.5 text-emerald-600" />
                      <span>
                        {m.meal_slot}: {m.title}
                      </span>
                    </button>
                  ))}
                </div>
              </Card>
            )}

            {/* Grouped Meal Cards */}
            <div className="space-y-6">
              {visibleGroups.map(({ slot, items }) => (
                <div key={slot} className="space-y-3">
                  <div className="flex items-center justify-between border-b border-slate-200 pb-2 dark:border-slate-800">
                    <h4 className="text-sm font-bold text-slate-900 sm:text-base dark:text-white">
                      {slot} — {items.length} Options
                    </h4>
                    {pickedMealsBySlot[slot] && (
                      <span className="text-xs font-semibold text-emerald-700 dark:text-emerald-400">
                        Picked: {pickedMealsBySlot[slot].title}
                      </span>
                    )}
                  </div>

                  <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                    {items.map((meal, idx) => {
                      const isLiked = likedIds.has(meal.id);
                      const isPicked = pickedMealsBySlot[meal.meal_slot]?.id === meal.id;
                      return (
                        <div
                          key={meal.id}
                          role="button"
                          tabIndex={0}
                          onClick={() => setActiveMealRecipe(meal)}
                          onKeyDown={(e) => {
                            if (e.key === 'Enter' || e.key === ' ') {
                              e.preventDefault();
                              setActiveMealRecipe(meal);
                            }
                          }}
                          className={cn(
                            'group flex flex-col justify-between gap-3 rounded-2xl border bg-white p-4 text-left shadow-xs transition-all hover:border-teal-500 hover:shadow-md focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 cursor-pointer dark:bg-slate-900 dark:hover:border-teal-500',
                            isPicked
                              ? 'border-emerald-500 ring-2 ring-emerald-100 dark:border-emerald-500 dark:ring-emerald-900/40'
                              : 'border-slate-200 dark:border-slate-800',
                          )}
                        >
                          <div className="space-y-2.5">
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <span className="rounded-full bg-teal-50 px-2.5 py-0.5 text-[11px] font-bold text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
                                Option {idx + 1}
                              </span>
                              <div className="flex items-center gap-2 text-[11px] font-medium text-slate-500 dark:text-slate-400">
                                <span className="inline-flex items-center gap-1">
                                  <Clock className="h-3.5 w-3.5" />
                                  {meal.prep_time_mins + meal.cook_time_mins}m
                                </span>
                                <span className="inline-flex items-center gap-1">
                                  <Flame className="h-3.5 w-3.5 text-amber-500" />
                                  {meal.calories_kcal} kcal
                                </span>
                                <button
                                  type="button"
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    handleToggleLike(meal);
                                  }}
                                  aria-label={isLiked ? `Unlike ${meal.title}` : `Like ${meal.title}`}
                                  title={
                                    isLiked ? 'Saved in Liked Recipes' : 'Save to Liked Recipes'
                                  }
                                  className={cn(
                                    'rounded-lg p-1 transition-colors cursor-pointer',
                                    isLiked
                                      ? 'bg-rose-50 text-rose-500 dark:bg-rose-950/40'
                                      : 'text-slate-400 hover:bg-slate-100 hover:text-rose-500 dark:hover:bg-slate-800',
                                  )}
                                >
                                  <Heart className={cn('h-4 w-4', isLiked && 'fill-rose-500')} />
                                </button>
                              </div>
                            </div>

                            <h5 className="text-sm font-bold text-slate-900 group-hover:text-teal-700 sm:text-base dark:text-white dark:group-hover:text-teal-300">
                              {meal.title}
                            </h5>

                            <p className="text-xs leading-relaxed text-slate-600 dark:text-slate-300">
                              {meal.short_description}
                            </p>

                            <p className="rounded-lg bg-slate-50 px-2.5 py-1.5 text-[11px] text-slate-700 dark:bg-slate-800/60 dark:text-slate-300">
                              {meal.why_recommended}
                            </p>
                          </div>

                          <div className="space-y-2.5 border-t border-slate-100 pt-3 dark:border-slate-800">
                            <div className="flex flex-wrap gap-1">
                              {meal.tags.slice(0, 3).map((tag) => (
                                <span
                                  key={tag}
                                  className="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300"
                                >
                                  {tag}
                                </span>
                              ))}
                            </div>

                            <div className="flex items-center justify-between gap-2">
                              <button
                                type="button"
                                onClick={(e) => {
                                  e.stopPropagation();
                                  handlePickMealForSlot(meal);
                                }}
                                className={cn(
                                  'inline-flex items-center gap-1 rounded-xl border px-2.5 py-1 text-[11px] font-bold transition-colors cursor-pointer',
                                  isPicked
                                    ? 'border-emerald-600 bg-emerald-600 text-white'
                                    : 'border-slate-300 bg-white text-slate-700 hover:border-teal-600 hover:text-teal-700 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200',
                                )}
                              >
                                <Check className="h-3 w-3" />
                                {isPicked ? 'Selected' : 'Select Option'}
                              </button>

                              <span className="inline-flex items-center gap-1 text-xs font-bold text-teal-700 group-hover:underline dark:text-teal-400">
                                <BookOpen className="h-3.5 w-3.5" />
                                Recipe &rarr;
                              </span>
                            </div>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      ) : null}

      {/* Full Recipe Modal */}
      {activeMealRecipe && (
        <RecipeModal
          meal={activeMealRecipe}
          activePlan={activePlan}
          isLiked={likedIds.has(activeMealRecipe.id)}
          onToggleLike={handleToggleLike}
          onClose={() => setActiveMealRecipe(null)}
        />
      )}
    </div>
  );
}
