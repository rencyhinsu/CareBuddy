import { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { ArrowUpDown, Filter, RotateCcw, Search, Syringe, X } from 'lucide-react';

import { Button } from '../../../components/ui/Button';
import { Card } from '../../../components/ui/Card';
import { getApiErrorMessage } from '../../../utils/errors';
import { listVaccines } from '../api/vaccineApi';
import { VaccineCard } from '../components/VaccineCard';

const SORT_OPTIONS = [
  { value: 'age_asc', label: 'Age: Youngest First' },
  { value: 'age_desc', label: 'Age: Oldest First' },
  { value: 'name_asc', label: 'Name: A to Z' },
  { value: 'name_desc', label: 'Name: Z to A' },
];

export function VaccinationPage() {
  const [searchInput, setSearchInput] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [ageGroup, setAgeGroup] = useState('');
  const [disease, setDisease] = useState('');
  const [program, setProgram] = useState('');
  const [sortBy, setSortBy] = useState('age_asc');

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(searchInput);
    }, 220);
    return () => clearTimeout(timer);
  }, [searchInput]);

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ['vaccines', debouncedSearch, ageGroup, disease, program, sortBy],
    queryFn: () =>
      listVaccines({
        search: debouncedSearch,
        ageGroup,
        disease,
        program,
        sortBy,
      }),
    placeholderData: (previousData) => previousData,
  });

  const vaccines = data?.items || [];
  const filterOptions = data?.filters || { age_groups: [], diseases: [], programs: [] };
  const hasActiveFilters = Boolean(searchInput.trim() || ageGroup || disease || program);

  function handleResetFilters() {
    setSearchInput('');
    setDebouncedSearch('');
    setAgeGroup('');
    setDisease('');
    setProgram('');
    setSortBy('age_asc');
  }

  const selectClass =
    'min-h-10 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs sm:text-sm text-slate-800 shadow-xs focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100';

  return (
    <div className="space-y-5">
      {/* Header Banner */}
      <Card className="bg-gradient-to-r from-teal-700 to-teal-600 p-5 text-white border-0 dark:from-teal-900 dark:to-teal-800">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold text-teal-50">
              <Syringe className="h-3.5 w-3.5" />
              Government of India (MoHFW / UIP) Reference
            </div>
            <h1 className="mt-2.5 text-xl font-bold sm:text-2xl">
              India Vaccination Directory
            </h1>
            <p className="mt-1 max-w-2xl text-xs sm:text-sm text-teal-50/90">
              Browse vaccines listed under India&apos;s Universal Immunization Programme (UIP) and
              MoHFW guidelines, including target diseases, recommended age, advantages, and side
              effects.
            </p>
          </div>
        </div>
      </Card>

      {/* Top Search + Filter & Sort Controls */}
      <Card className="space-y-4 p-4 sm:p-5">
        {/* Search Input at Top */}
        <div className="relative">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="search"
            aria-label="Search vaccines"
            placeholder="Search vaccines by name, disease (e.g. Polio, TB, HPV), or age..."
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            className="block w-full min-h-11 rounded-xl border border-slate-300 bg-white pl-10 pr-10 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 shadow-xs focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          />
          {searchInput && (
            <button
              type="button"
              onClick={() => {
                setSearchInput('');
                setDebouncedSearch('');
              }}
              aria-label="Clear search"
              className="absolute right-3 top-1/2 -translate-y-1/2 rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-slate-800 cursor-pointer"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>

        {/* Filters & Sorting */}
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div className="space-y-1">
            <label
              htmlFor="filter-age-group"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <Filter className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Filter by Age
            </label>
            <select
              id="filter-age-group"
              value={ageGroup}
              onChange={(e) => setAgeGroup(e.target.value)}
              className={selectClass}
            >
              <option value="">All Age Groups</option>
              {filterOptions.age_groups.map((option) => (
                <option key={option} value={option}>
                  {option}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1">
            <label
              htmlFor="filter-disease"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <Filter className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Filter by Disease
            </label>
            <select
              id="filter-disease"
              value={disease}
              onChange={(e) => setDisease(e.target.value)}
              className={selectClass}
            >
              <option value="">All Diseases</option>
              {filterOptions.diseases.map((option) => (
                <option key={option} value={option}>
                  {option}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1">
            <label
              htmlFor="filter-program"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <Filter className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Govt Program
            </label>
            <select
              id="filter-program"
              value={program}
              onChange={(e) => setProgram(e.target.value)}
              className={selectClass}
            >
              <option value="">All Programs</option>
              {filterOptions.programs.map((option) => (
                <option key={option} value={option}>
                  {option}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1">
            <label
              htmlFor="sort-vaccines"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <ArrowUpDown className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Sort By
            </label>
            <select
              id="sort-vaccines"
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className={selectClass}
            >
              {SORT_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Status Bar */}
        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 text-xs text-slate-500 dark:border-slate-800 dark:text-slate-400">
          <span>
            Showing <strong className="text-slate-800 dark:text-slate-100">{vaccines.length}</strong>{' '}
            of {data?.total_catalog ?? vaccines.length} vaccines
          </span>

          {hasActiveFilters && (
            <Button type="button" variant="ghost" size="sm" onClick={handleResetFilters}>
              <RotateCcw className="h-3.5 w-3.5" />
              Reset Filters
            </Button>
          )}
        </div>
      </Card>

      {/* Results Grid */}
      {isLoading ? (
        <Card className="p-8 text-center text-sm text-slate-500 dark:text-slate-400">
          Loading India immunization catalog...
        </Card>
      ) : isError ? (
        <Card className="border-rose-200 bg-rose-50 p-5 text-sm font-medium text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">
          {getApiErrorMessage(error, 'Unable to load vaccines.')}
        </Card>
      ) : vaccines.length === 0 ? (
        <Card className="p-8 text-center">
          <p className="text-sm font-medium text-slate-700 dark:text-slate-200">
            No vaccines match your current search or filters.
          </p>
          <div className="mt-4">
            <Button type="button" variant="secondary" size="sm" onClick={handleResetFilters}>
              Clear All Filters
            </Button>
          </div>
        </Card>
      ) : (
        <div className="grid gap-4 lg:grid-cols-2">
          {vaccines.map((vaccine) => (
            <VaccineCard key={vaccine.id} vaccine={vaccine} />
          ))}
        </div>
      )}

      <p className="text-center text-xs text-slate-500 dark:text-slate-400">
        Disclaimer: This schedule is for informational reference based on MoHFW / UIP India
        guidelines. Always consult a qualified pediatrician or physician before vaccination.
      </p>
    </div>
  );
}
