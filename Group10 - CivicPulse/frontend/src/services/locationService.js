// All location concerns: GPS fetch + reverse geocoding.
// Reverse geocoding is proxied through our FastAPI backend —
// the backend calls Nominatim (OpenStreetMap, free, no key needed)
// so we never expose a third-party API key on the client.

import api from "./api";

/**
 * Returns { lat, lng } from the device GPS.
 * Throws a plain Error with a user-friendly message on failure.
 */
export function fetchGPSCoords() {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error("Geolocation is not supported by your browser."));
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => resolve({ lat: pos.coords.latitude, lng: pos.coords.longitude }),
      ()    => reject(new Error("Location access denied. Allow GPS or type an address.")),
      { timeout: 10000 }
    );
  });
}

/**
 * Reverse-geocodes { lat, lng } → human-readable label string.
 *
 * Calls GET /geocode/reverse?lat=&lng= on our FastAPI backend.
 * The backend handler (to be written in a new geocode_routes.py) calls
 * the Nominatim API and returns { label: "Sector 7, Pune, Maharashtra" }.
 *
 * Falls back to a raw coordinate string if the backend call fails,
 * so the form stays functional even before the endpoint is implemented.
 */
export async function reverseGeocode(lat, lng) {
  try {
    const { data } = await api.get("/geocode/reverse", { params: { lat, lng } });
    return data.label;
  } catch {
    // Graceful degradation — show raw coords until endpoint is live
    return `${lat.toFixed(5)}, ${lng.toFixed(5)}`;
  }
}

/**
 * Forward-geocodes a text address → { lat, lng, label }.
 *
 * Calls GET /geocode/forward?address= on our FastAPI backend.
 * Useful if we want to pin a typed address on the heatmap later.
 * Not used in the current form, but exported for future use.
 */
export async function forwardGeocode(address) {
  const { data } = await api.get("/geocode/forward", { params: { address } });
  return data; // { lat, lng, label }
}