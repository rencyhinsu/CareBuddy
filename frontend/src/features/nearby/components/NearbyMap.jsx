import { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

const GOOGLE_MAPS_API_KEY = import.meta.env.VITE_GOOGLE_MAPS_API_KEY || '';

const CATEGORY_COLORS = {
  Hospital: '#e11d48',
  'Medical Store': '#059669',
  'Diagnostic & Lab': '#0284c7',
  'Emergency & Clinic': '#d97706',
};

function escapeHtml(text) {
  return String(text ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function buildPopupHtml(place) {
  const ratingText =
    place.rating !== null && place.rating !== undefined
      ? `★ ${escapeHtml(place.rating)} • `
      : '';
  return `
    <div style="min-width:190px;font-family:system-ui,sans-serif;line-height:1.4">
      <div style="font-weight:700;font-size:13px;color:#0f172a">${escapeHtml(place.name)}</div>
      <div style="font-size:11px;color:#0f766e;font-weight:600;margin-top:2px">
        ${escapeHtml(place.category)} • ${ratingText}${escapeHtml(place.distance_km)} km
      </div>
      <div style="font-size:11px;color:#475569;margin-top:4px">${escapeHtml(place.opening_hours_label)}</div>
      <div style="font-size:11px;color:#64748b;margin-top:2px">${escapeHtml(place.address)}</div>
      <a href="${escapeHtml(place.google_maps_url)}" target="_blank" rel="noopener noreferrer"
         style="display:inline-block;margin-top:6px;font-size:11px;font-weight:600;color:#0d9488;text-decoration:underline">
        Directions in Google Maps →
      </a>
    </div>
  `;
}

let googleMapsPromise = null;

function loadGoogleMapsSdk(apiKey) {
  if (window.google?.maps) return Promise.resolve(window.google.maps);
  if (!googleMapsPromise) {
    googleMapsPromise = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = `https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(apiKey)}`;
      script.async = true;
      script.defer = true;
      script.onload = () => {
        if (window.google?.maps) resolve(window.google.maps);
        else reject(new Error('Google Maps SDK failed to initialize.'));
      };
      script.onerror = () => reject(new Error('Could not load Google Maps script.'));
      document.head.appendChild(script);
    });
  }
  return googleMapsPromise;
}

export function NearbyMap({
  center,
  places,
  selectedPlaceId,
  onSelectPlace,
  usingLiveOsm = false,
}) {
  const containerRef = useRef(null);
  const leafletMapRef = useRef(null);
  const leafletLayerRef = useRef(null);
  const leafletMarkersRef = useRef({});

  const googleMapRef = useRef(null);
  const googleMarkersRef = useRef({});
  const googleInfoRef = useRef(null);

  const [useGoogleMaps, setUseGoogleMaps] = useState(Boolean(GOOGLE_MAPS_API_KEY));
  const [mapError, setMapError] = useState('');

  // Initialize & update Google Maps when VITE_GOOGLE_MAPS_API_KEY is configured
  useEffect(() => {
    if (!useGoogleMaps || !GOOGLE_MAPS_API_KEY || !containerRef.current) return undefined;
    let cancelled = false;

    async function renderGoogleMap() {
      try {
        const maps = await loadGoogleMapsSdk(GOOGLE_MAPS_API_KEY);
        if (cancelled || !containerRef.current) return;

        if (!googleMapRef.current) {
          googleMapRef.current = new maps.Map(containerRef.current, {
            center: { lat: center.latitude, lng: center.longitude },
            zoom: 12,
            mapTypeControl: false,
            streetViewControl: false,
          });
          googleInfoRef.current = new maps.InfoWindow();
        }

        const map = googleMapRef.current;
        Object.values(googleMarkersRef.current).forEach((m) => m.setMap(null));
        googleMarkersRef.current = {};

        const bounds = new maps.LatLngBounds();
        places.forEach((place) => {
          const color = CATEGORY_COLORS[place.category] || '#0d9488';
          const marker = new maps.Marker({
            position: { lat: place.latitude, lng: place.longitude },
            map,
            title: place.name,
            icon: {
              path: maps.SymbolPath.CIRCLE,
              scale: place.id === selectedPlaceId ? 10 : 8,
              fillColor: color,
              fillOpacity: 0.95,
              strokeColor: '#ffffff',
              strokeWeight: 2,
            },
          });

          marker.addListener('click', () => {
            onSelectPlace?.(place.id);
            googleInfoRef.current?.setContent(buildPopupHtml(place));
            googleInfoRef.current?.open(map, marker);
          });

          googleMarkersRef.current[place.id] = marker;
          bounds.extend({ lat: place.latitude, lng: place.longitude });
        });

        if (places.length > 0) {
          map.fitBounds(bounds, 48);
        } else {
          map.setCenter({ lat: center.latitude, lng: center.longitude });
          map.setZoom(12);
        }
      } catch (err) {
        if (!cancelled) {
          setMapError(err?.message || 'Google Maps failed to load; switched to OpenStreetMap.');
          setUseGoogleMaps(false);
        }
      }
    }

    renderGoogleMap();
    return () => {
      cancelled = true;
    };
  }, [useGoogleMaps, center.latitude, center.longitude, places, selectedPlaceId, onSelectPlace]);

  // Open Google InfoWindow when selectedPlaceId changes
  useEffect(() => {
    if (!useGoogleMaps || !selectedPlaceId || !googleMapRef.current) return;
    const marker = googleMarkersRef.current[selectedPlaceId];
    const place = places.find((p) => p.id === selectedPlaceId);
    if (marker && place && googleInfoRef.current) {
      googleMapRef.current.panTo(marker.getPosition());
      googleInfoRef.current.setContent(buildPopupHtml(place));
      googleInfoRef.current.open(googleMapRef.current, marker);
    }
  }, [useGoogleMaps, selectedPlaceId, places]);

  // Initialize & update Leaflet OpenStreetMap fallback when Google Maps key is absent
  useEffect(() => {
    if (useGoogleMaps || !containerRef.current) return undefined;

    if (!leafletMapRef.current) {
      const map = L.map(containerRef.current, {
        center: [center.latitude, center.longitude],
        zoom: 12,
        scrollWheelZoom: true,
      });
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
        maxZoom: 19,
      }).addTo(map);

      leafletLayerRef.current = L.layerGroup().addTo(map);
      leafletMapRef.current = map;
    }

    const map = leafletMapRef.current;
    const layer = leafletLayerRef.current;
    layer.clearLayers();
    leafletMarkersRef.current = {};

    const bounds = [];
    places.forEach((place) => {
      const color = CATEGORY_COLORS[place.category] || '#0d9488';
      const isSelected = place.id === selectedPlaceId;
      const marker = L.circleMarker([place.latitude, place.longitude], {
        radius: isSelected ? 11 : 8,
        color: '#ffffff',
        weight: isSelected ? 3 : 2,
        fillColor: color,
        fillOpacity: 0.95,
      });

      marker.bindPopup(buildPopupHtml(place));
      marker.on('click', () => {
        onSelectPlace?.(place.id);
      });
      marker.addTo(layer);
      leafletMarkersRef.current[place.id] = marker;
      bounds.push([place.latitude, place.longitude]);
    });

    if (bounds.length > 1) {
      map.fitBounds(bounds, { padding: [36, 36], maxZoom: 14 });
    } else if (bounds.length === 1) {
      map.setView(bounds[0], 14);
    } else {
      map.setView([center.latitude, center.longitude], 12);
    }

    return undefined;
  }, [useGoogleMaps, center.latitude, center.longitude, places, selectedPlaceId, onSelectPlace]);

  // Open Leaflet popup when user clicks "Show on Map" on a card below
  useEffect(() => {
    if (useGoogleMaps || !selectedPlaceId || !leafletMapRef.current) return;
    const marker = leafletMarkersRef.current[selectedPlaceId];
    if (marker) {
      leafletMapRef.current.panTo(marker.getLatLng());
      marker.openPopup();
    }
  }, [useGoogleMaps, selectedPlaceId]);

  useEffect(() => {
    return () => {
      if (leafletMapRef.current) {
        leafletMapRef.current.remove();
        leafletMapRef.current = null;
      }
    };
  }, []);

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex flex-wrap items-center gap-3">
          {Object.entries(CATEGORY_COLORS).map(([label, color]) => (
            <span
              key={label}
              className="inline-flex items-center gap-1.5 font-medium text-slate-600 dark:text-slate-300"
            >
              <span
                className="h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: color }}
                aria-hidden="true"
              />
              {label}
            </span>
          ))}
        </div>

        <span className="text-slate-500 dark:text-slate-400">
          {useGoogleMaps
            ? 'Google Maps Live'
            : usingLiveOsm
              ? 'Live OpenStreetMap + CareBuddy Directory'
              : 'Interactive Map (OpenStreetMap)'}
        </span>
      </div>

      {mapError && (
        <p className="rounded-lg bg-amber-50 px-3 py-1.5 text-xs text-amber-800 dark:bg-amber-950/40 dark:text-amber-300">
          {mapError}
        </p>
      )}

      <div
        ref={containerRef}
        className="h-[320px] sm:h-[380px] w-full overflow-hidden rounded-2xl border border-slate-200 bg-slate-100 dark:border-slate-800 dark:bg-slate-900 z-0"
      />
    </div>
  );
}
