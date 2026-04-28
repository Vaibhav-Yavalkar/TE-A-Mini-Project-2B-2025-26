import { useState, useCallback, useRef, useEffect } from "react";
import { supabase } from "@/integrations/supabase/client";

export interface RouteHighlights {
  lighting: "good" | "moderate" | "poor";
  publicPlaces: number;
  incidents: "low" | "medium" | "high";
}

export interface RouteOption {
  type: "safe" | "fast" | "balanced";
  distance: string;
  duration: string;
  safetyScore: number;
  path: [number, number][];
  highlights: RouteHighlights;
  isSelected?: boolean;
}

export interface Location {
  lat: number;
  lng: number;
  name: string;
}

interface GeocodingResult {
  lat: number;
  lng: number;
  name: string;
  displayName: string;
}

interface UseRoutingReturn {
  routes: RouteOption[];
  isLoadingRoutes: boolean;
  routeError: string | null;
  fetchRoutes: (start: Location, end: Location, safetyPreference: number) => Promise<void>;
  searchLocations: (query: string) => Promise<GeocodingResult[]>;
  reverseGeocode: (lat: number, lng: number) => Promise<GeocodingResult | null>;
  isSearching: boolean;
  userLocation: Location | null;
  isTrackingLocation: boolean;
  startLocationTracking: () => void;
  stopLocationTracking: () => void;
  locationError: string | null;
}

export function useRouting(): UseRoutingReturn {
  const [routes, setRoutes] = useState<RouteOption[]>([]);
  const [isLoadingRoutes, setIsLoadingRoutes] = useState(false);
  const [routeError, setRouteError] = useState<string | null>(null);
  const [isSearching, setIsSearching] = useState(false);
  const [userLocation, setUserLocation] = useState<Location | null>(null);
  const [isTrackingLocation, setIsTrackingLocation] = useState(false);
  const [locationError, setLocationError] = useState<string | null>(null);

  const watchIdRef = useRef<number | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (watchIdRef.current !== null) {
        navigator.geolocation.clearWatch(watchIdRef.current);
      }
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
    };
  }, []);

  const fetchRoutes = useCallback(async (start: Location, end: Location, safetyPreference: number) => {
    // Cancel any pending request
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    abortControllerRef.current = new AbortController();

    setIsLoadingRoutes(true);
    setRouteError(null);

    try {
      const response = await fetch(
        `${import.meta.env.VITE_SUPABASE_URL}/functions/v1/get-routes`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY}`,
          },
          body: JSON.stringify({
            start: { lat: start.lat, lng: start.lng },
            end: { lat: end.lat, lng: end.lng },
            safetyPreference,
          }),
          signal: abortControllerRef.current.signal,
        }
      );

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || `Failed to fetch routes (${response.status})`);
      }

      const data = await response.json();
      setRoutes(data.routes || []);
    } catch (error) {
      if ((error as Error).name === "AbortError") {
        return; // Ignore aborted requests
      }
      console.error("Route fetch error:", error);
      setRouteError((error as Error).message);
      setRoutes([]);
    } finally {
      setIsLoadingRoutes(false);
    }
  }, []);

  const searchLocations = useCallback(async (query: string): Promise<GeocodingResult[]> => {
    if (!query || query.length < 2) return [];

    setIsSearching(true);
    try {
      const response = await fetch(
        `${import.meta.env.VITE_SUPABASE_URL}/functions/v1/geocode?q=${encodeURIComponent(query)}`,
        {
          headers: {
            Authorization: `Bearer ${import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY}`,
          },
        }
      );

      if (!response.ok) {
        console.error("Geocode search failed:", response.status);
        return [];
      }

      const data = await response.json();
      return data.results || [];
    } catch (error) {
      console.error("Search error:", error);
      return [];
    } finally {
      setIsSearching(false);
    }
  }, []);

  const reverseGeocode = useCallback(async (lat: number, lng: number): Promise<GeocodingResult | null> => {
    try {
      const response = await fetch(
        `${import.meta.env.VITE_SUPABASE_URL}/functions/v1/geocode?lat=${lat}&lng=${lng}`,
        {
          headers: {
            Authorization: `Bearer ${import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY}`,
          },
        }
      );

      if (!response.ok) {
        console.error("Reverse geocode failed:", response.status);
        return null;
      }

      const data = await response.json();
      return data.result || null;
    } catch (error) {
      console.error("Reverse geocode error:", error);
      return null;
    }
  }, []);

  const startLocationTracking = useCallback(() => {
    if (!navigator.geolocation) {
      setLocationError("Geolocation is not supported by your browser");
      return;
    }

    setLocationError(null);
    setIsTrackingLocation(true);

    // Get initial position
    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const { latitude, longitude } = position.coords;
        const geocoded = await reverseGeocode(latitude, longitude);
        setUserLocation({
          lat: latitude,
          lng: longitude,
          name: geocoded?.name || "Current Location",
        });
      },
      (error) => {
        console.error("Geolocation error:", error);
        setLocationError(getGeolocationErrorMessage(error));
        setIsTrackingLocation(false);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );

    // Start watching position
    watchIdRef.current = navigator.geolocation.watchPosition(
      async (position) => {
        const { latitude, longitude } = position.coords;
        const geocoded = await reverseGeocode(latitude, longitude);
        setUserLocation({
          lat: latitude,
          lng: longitude,
          name: geocoded?.name || "Current Location",
        });
      },
      (error) => {
        console.error("Watch position error:", error);
        setLocationError(getGeolocationErrorMessage(error));
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 5000 }
    );
  }, [reverseGeocode]);

  const stopLocationTracking = useCallback(() => {
    if (watchIdRef.current !== null) {
      navigator.geolocation.clearWatch(watchIdRef.current);
      watchIdRef.current = null;
    }
    setIsTrackingLocation(false);
  }, []);

  return {
    routes,
    isLoadingRoutes,
    routeError,
    fetchRoutes,
    searchLocations,
    reverseGeocode,
    isSearching,
    userLocation,
    isTrackingLocation,
    startLocationTracking,
    stopLocationTracking,
    locationError,
  };
}

function getGeolocationErrorMessage(error: GeolocationPositionError): string {
  switch (error.code) {
    case error.PERMISSION_DENIED:
      return "Location permission denied. Please enable location access.";
    case error.POSITION_UNAVAILABLE:
      return "Location information unavailable.";
    case error.TIMEOUT:
      return "Location request timed out.";
    default:
      return "An unknown error occurred while getting location.";
  }
}
