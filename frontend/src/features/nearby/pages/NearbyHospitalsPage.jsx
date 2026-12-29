import { useEffect, useRef, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  ArrowUpDown,
  Clock,
  Crosshair,
  Filter,
  Hospital,
  MapPin,
  RotateCcw,
  Search,
  X,
} from 'lucide-react';

import { Button } from '../../../components/ui/Button';
import { Card } from '../../../components/ui/Card';
import { getApiErrorMessage } from '../../../utils/errors';
import { listNearbyPlaces } from '../api/placesApi';
import { NearbyMap } from '../components/NearbyMap';
import { PlaceCard } from '../components/PlaceCard';

const SORT_OPTIONS = [
  { value: 'distance_asc', label: 'Distance: Nearest First' },
  { value: 'rating_desc', label: 'Rating: Highest First' },
  { value: 'price_asc', label: 'Price: Low to High' },
  { value: 'price_desc', label: 'Price: High to Low' },
];

export function NearbyHospitalsPage() {
  const mapSectionRef = useRef(null);

  const [regionInput, setRegionInput] = useState('Surat');
  const [activeRegion, setActiveRegion] = useState('Surat');
  const [gpsCoords, setGpsCoords] = useState(null);
  const [gpsError, setGpsError] = useState('');
  const [radiusKm, setRadiusKm] = useState(12);

  const [searchInput, setSearchInput] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');

  const [category, setCategory] = useState('');
  const [disease, setDisease] = useState('');
  const [patientType, setPatientType] = useState('');
  const [priceTier, setPriceTier] = useState('');
  const [minRating, setMinRating] = useState('');
  const [openMode, setOpenMode] = useState('any'); // any | open_now | 24h | at_time
  const [openAtTime, setOpenAtTime] = useState('22:00');
  const [sortBy, setSortBy] = useState('distance_asc');

  const [selectedPlaceId, setSelectedPlaceId] = useState(null);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(searchInput);
    }, 220);
    return () => clearTimeout(timer);
  }, [searchInput]);

  const { data, isLoading, isError, error } = useQuery({
    queryKey: [
      'nearby-places',
      activeRegion,
      gpsCoords?.lat ?? null,
      gpsCoords?.lng ?? null,
      radiusKm,
      debouncedSearch,
      category,
      disease,
      patientType,
      priceTier,
      minRating,
      openMode,
      openMode === 'at_time' ? openAtTime : '',
      sortBy,
    ],
    queryFn: () =>
      listNearbyPlaces({
        region: gpsCoords ? '' : activeRegion,
        lat: gpsCoords?.lat ?? null,
        lng: gpsCoords?.lng ?? null,
        radiusKm,
        search: debouncedSearch,
        category,
        disease,
        patientType,
        priceTier,
        minRating,
        openMode,
        openAtTime,
        sortBy,
      }),
    placeholderData: (prev) => prev,
  });

  const places = data?.items || [];
  const center = data?.center || { name: activeRegion, latitude: 21.1702, longitude: 72.8311 };
  const filters = data?.filters || {
    regions: ['Surat', 'Mumbai', 'Ahmedabad', 'Delhi', 'Bengaluru', 'Pune', 'Hyderabad', 'Chennai'],
    categories: ['Hospital', 'Medical Store', 'Diagnostic & Lab', 'Emergency & Clinic'],
    diseases: [],
    patient_types: ['All Ages', 'Children', 'Adult', 'Women & Maternity', 'Senior Care'],
    price_tiers: ['Free / Govt', 'Affordable', 'Moderate', 'Premium'],
  };

  function handleRegionSelect(nextRegion) {
    setGpsCoords(null);
    setGpsError('');
    setRegionInput(nextRegion);
    setActiveRegion(nextRegion);
    setSelectedPlaceId(null);
  }

  function handleRegionSubmit(event) {
    event.preventDefault();
    if (!regionInput.trim()) return;
    handleRegionSelect(regionInput.trim());
  }

  function handleUseMyLocation() {
    setGpsError('');
    if (!window.navigator?.geolocation) {
      setGpsError('Geolocation is not supported by your browser.');
      return;
    }
    window.navigator.geolocation.getCurrentPosition(
      (pos) => {
        setGpsCoords({ lat: pos.coords.latitude, lng: pos.coords.longitude });
        setRegionInput('Current Location');
        setSelectedPlaceId(null);
      },
      () => {
        setGpsError('Location permission denied. Please choose a city/region instead.');
      },
      { timeout: 8000 },
    );
  }

  function handleResetFilters() {
    setSearchInput('');
    setDebouncedSearch('');
    setCategory('');
    setDisease('');
    setPatientType('');
    setPriceTier('');
    setMinRating('');
    setOpenMode('any');
    setSortBy('distance_asc');
    setSelectedPlaceId(null);
  }

  function handleShowOnMap(placeId) {
    setSelectedPlaceId(placeId);
    mapSectionRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  const hasFilters = Boolean(
    searchInput.trim() ||
      category ||
      disease ||
      patientType ||
      priceTier ||
      minRating ||
      openMode !== 'any',
  );

  const selectClass =
    'min-h-10 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs sm:text-sm text-slate-800 shadow-xs focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100';

  return (
    <div className="space-y-5">
      {/* Header Banner */}
      <Card className="bg-gradient-to-r from-teal-700 to-teal-600 p-5 text-white border-0 dark:from-teal-900 dark:to-teal-800">
        <div className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold text-teal-50">
          <Hospital className="h-3.5 w-3.5" />
          Google Maps & Healthcare Services Locator
        </div>
        <h1 className="mt-2.5 text-xl font-bold sm:text-2xl">
          Nearby Hospitals, Medical Stores & Clinics
        </h1>
        <p className="mt-1 max-w-2xl text-xs sm:text-sm text-teal-50/90">
          Search by name or switch cities (e.g., search Mumbai hospitals while in Surat), filter by
          time open, disease, patient type, price, and ratings—every match updates live on the map.
        </p>
      </Card>

      {/* Search, Region Switcher & Filter Toolbar */}
      <Card className="space-y-4 p-4 sm:p-5">
        <div className="grid gap-3 lg:grid-cols-[1fr_auto]">
          {/* Search by Name */}
          <div className="relative">
            <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="search"
              aria-label="Search hospitals and medical stores by name"
              placeholder="Search hospital, medical store, or clinic by name..."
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
                className="absolute right-3 top-1/2 -translate-y-1/2 rounded-lg p-1 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 cursor-pointer"
              >
                <X className="h-4 w-4" />
              </button>
            )}
          </div>

          {/* Region Search + GPS Button */}
          <form onSubmit={handleRegionSubmit} className="flex flex-wrap items-center gap-2">
            <div className="relative flex-1 sm:w-52">
              <MapPin className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-teal-600 dark:text-teal-400" />
              <input
                type="text"
                list="region-suggestions"
                aria-label="Select or type city or region"
                placeholder="City / Region (e.g. Mumbai)"
                value={regionInput}
                onChange={(e) => setRegionInput(e.target.value)}
                className="block w-full min-h-11 rounded-xl border border-slate-300 bg-white pl-9 pr-3 py-2 text-sm text-slate-900 shadow-xs focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
              />
              <datalist id="region-suggestions">
                {filters.regions.map((r) => (
                  <option key={r} value={r} />
                ))}
              </datalist>
            </div>
            <Button type="submit" variant="secondary" size="md">
              Set Region
            </Button>
            <Button type="button" variant="outline" size="md" onClick={handleUseMyLocation}>
              <Crosshair className="h-4 w-4 text-teal-600 dark:text-teal-400" />
              My GPS
            </Button>
          </form>
        </div>

        {/* Quick Region Chips */}
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-xs font-medium text-slate-500 dark:text-slate-400 mr-1">
            Quick Regions:
          </span>
          {filters.regions.map((r) => (
            <button
              key={r}
              type="button"
              onClick={() => handleRegionSelect(r)}
              className={`rounded-full px-3 py-1 text-xs font-semibold transition-colors cursor-pointer ${
                !gpsCoords && center.name.toLowerCase() === r.toLowerCase()
                  ? 'bg-teal-600 text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700'
              }`}
            >
              {r}
            </button>
          ))}
        </div>

        {gpsError && (
          <p className="text-xs font-medium text-amber-700 dark:text-amber-300">{gpsError}</p>
        )}

        {/* Filters & Sorting */}
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div className="space-y-1">
            <label
              htmlFor="nearby-category"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <Filter className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Service Category
            </label>
            <select
              id="nearby-category"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className={selectClass}
            >
              <option value="">All Services</option>
              {filters.categories.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1">
            <label
              htmlFor="nearby-disease"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <Filter className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Disease / Specialty
            </label>
            <select
              id="nearby-disease"
              value={disease}
              onChange={(e) => setDisease(e.target.value)}
              className={selectClass}
            >
              <option value="">All Diseases</option>
              {filters.diseases.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1">
            <label
              htmlFor="nearby-patient-type"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <Filter className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Type (Children / Adult)
            </label>
            <select
              id="nearby-patient-type"
              value={patientType}
              onChange={(e) => setPatientType(e.target.value)}
              className={selectClass}
            >
              <option value="">All Patient Types</option>
              {filters.patient_types.map((pt) => (
                <option key={pt} value={pt}>
                  {pt}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1">
            <label
              htmlFor="nearby-price"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <Filter className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Price Tier
            </label>
            <select
              id="nearby-price"
              value={priceTier}
              onChange={(e) => setPriceTier(e.target.value)}
              className={selectClass}
            >
              <option value="">All Prices</option>
              {filters.price_tiers.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1">
            <label
              htmlFor="nearby-rating"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <Filter className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Minimum Rating
            </label>
            <select
              id="nearby-rating"
              value={minRating}
              onChange={(e) => setMinRating(e.target.value)}
              className={selectClass}
            >
              <option value="">Any Rating</option>
              <option value="3.5">3.5+ ★</option>
              <option value="4.0">4.0+ ★</option>
              <option value="4.5">4.5+ ★</option>
            </select>
          </div>

          <div className="space-y-1">
            <label
              htmlFor="nearby-open-mode"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <Clock className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Open At Time
            </label>
            <select
              id="nearby-open-mode"
              value={openMode}
              onChange={(e) => setOpenMode(e.target.value)}
              className={selectClass}
            >
              <option value="any">Any Time</option>
              <option value="open_now">Open Now</option>
              <option value="24h">Open 24 Hours</option>
              <option value="at_time">Open at Specific Time</option>
            </select>
          </div>

          {openMode === 'at_time' && (
            <div className="space-y-1">
              <label
                htmlFor="nearby-time-picker"
                className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
              >
                <Clock className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
                Select Time
              </label>
              <input
                id="nearby-time-picker"
                type="time"
                value={openAtTime}
                onChange={(e) => setOpenAtTime(e.target.value)}
                className={selectClass}
              />
            </div>
          )}

          <div className="space-y-1">
            <label
              htmlFor="nearby-radius"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <MapPin className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Search Radius
            </label>
            <select
              id="nearby-radius"
              value={radiusKm}
              onChange={(e) => setRadiusKm(Number(e.target.value))}
              className={selectClass}
            >
              <option value={5}>Within 5 km</option>
              <option value={12}>Within 12 km</option>
              <option value={20}>Within 20 km</option>
              <option value={30}>Within 30 km</option>
            </select>
          </div>

          <div className="space-y-1">
            <label
              htmlFor="nearby-sort"
              className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300"
            >
              <ArrowUpDown className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
              Sort By
            </label>
            <select
              id="nearby-sort"
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className={selectClass}
            >
              {SORT_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 text-xs text-slate-500 dark:border-slate-800 dark:text-slate-400">
          <span>
            Showing <strong className="text-slate-800 dark:text-slate-100">{places.length}</strong>{' '}
            places in <strong className="text-slate-800 dark:text-slate-100">{center.name}</strong>
          </span>

          {hasFilters && (
            <Button type="button" variant="ghost" size="sm" onClick={handleResetFilters}>
              <RotateCcw className="h-3.5 w-3.5" />
              Reset Filters
            </Button>
          )}
        </div>
      </Card>

      {/* Map Above (Shows Exact Filtered Results) */}
      <div ref={mapSectionRef}>
        <Card className="p-4 sm:p-5">
          <NearbyMap
            center={center}
            places={places}
            selectedPlaceId={selectedPlaceId}
            onSelectPlace={setSelectedPlaceId}
            usingLiveOsm={Boolean(data?.using_live_osm)}
          />
        </Card>
      </div>

      {/* Nearby Hospitals & Medical Stores List Below */}
      <section className="space-y-4">
        <h2 className="text-lg font-bold text-slate-900 dark:text-white">
          Nearby Hospitals, Medical Stores & Services ({places.length})
        </h2>

        {isLoading ? (
          <Card className="p-8 text-center text-sm text-slate-500 dark:text-slate-400">
            Loading nearby healthcare places...
          </Card>
        ) : isError ? (
          <Card className="border-rose-200 bg-rose-50 p-5 text-sm font-medium text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">
            {getApiErrorMessage(error, 'Unable to load nearby hospitals.')}
          </Card>
        ) : places.length === 0 ? (
          <Card className="p-8 text-center">
            <p className="text-sm font-medium text-slate-700 dark:text-slate-200">
              No hospitals or medical stores match your current filters in {center.name}.
            </p>
            <div className="mt-4">
              <Button type="button" variant="secondary" size="sm" onClick={handleResetFilters}>
                Clear Filters
              </Button>
            </div>
          </Card>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {places.map((place) => (
              <PlaceCard
                key={place.id}
                place={place}
                isSelected={selectedPlaceId === place.id}
                onShowOnMap={handleShowOnMap}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
