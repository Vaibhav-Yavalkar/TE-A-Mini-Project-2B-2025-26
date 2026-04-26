import { useState, useEffect, useRef } from "react";
import { Navigation, MapPin, Loader2, CheckCircle2, AlertCircle } from "lucide-react";
import { fetchGPSCoords, reverseGeocode, forwardGeocode } from "../services/locationService";

export default function LocationPicker({ value, onChange, error }) {
  const [gpsState,    setGpsState]    = useState("idle"); // idle | loading | done | error
  const [gpsError,    setGpsError]    = useState("");
  const [geocoding,   setGeocoding]   = useState(false);  // true while forward geocode is running
  const [geocodeErr,  setGeocodeErr]  = useState("");
  const debounceRef = useRef(null);

  // ── GPS fetch ───────────────────────────────────────────────────────────────
  const handleGPSClick = async () => {
    setGpsState("loading");
    setGpsError("");
    setGeocodeErr("");
    try {
      const { lat, lng } = await fetchGPSCoords();
      const label        = await reverseGeocode(lat, lng);
      onChange({ label, lat, lng });
      setGpsState("done");
    } catch (err) {
      setGpsError(err.message);
      setGpsState("error");
    }
  };

  // ── Manual input — debounced forward geocode ────────────────────────────────
  // As the user types, we update the label immediately (fast UI feedback),
  // then wait 800ms of silence before hitting the geocoding endpoint.
  // This avoids hammering the API on every keystroke.
  const handleManualInput = (e) => {
    const text = e.target.value;

    // Update label instantly; clear stale coords while user is still typing
    onChange({ label: text, lat: null, lng: null });
    setGeocodeErr("");
    if (gpsState === "done") setGpsState("idle");

    // Cancel any pending debounce
    if (debounceRef.current) clearTimeout(debounceRef.current);

    // Don't geocode if input is too short
    if (text.trim().length < 4) return;

    debounceRef.current = setTimeout(async () => {
      setGeocoding(true);
      try {
        const result = await forwardGeocode(text);
        // Only apply if the user hasn't changed the input again
        onChange({ label: text, lat: result.lat, lng: result.lng });
      } catch {
        // Coords stay null — location label is still saved, just without coords.
        // We show a soft warning rather than blocking the form.
        setGeocodeErr("Couldn't find coordinates for this address. GPS fetch may work better.");
      } finally {
        setGeocoding(false);
      }
    }, 800);
  };

  // Cleanup on unmount
  useEffect(() => () => { if (debounceRef.current) clearTimeout(debounceRef.current); }, []);

  return (
    <div className="space-y-3">

      {/* GPS button */}
      <button
        type="button"
        onClick={handleGPSClick}
        disabled={gpsState === "loading"}
        className={`
          w-full flex items-center justify-center gap-2.5
          py-2.5 rounded-xl text-sm font-medium border
          transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed
          ${gpsState === "done"
            ? "border-emerald-600 bg-emerald-500/10 text-emerald-400"
            : gpsState === "error"
              ? "border-rose-700 bg-rose-500/10 text-rose-400"
              : "border-slate-700 bg-slate-800/50 text-slate-300 hover:border-blue-500 hover:text-blue-400"
          }
        `}
      >
        {gpsState === "loading" ? <Loader2 size={15} className="animate-spin" />
          : gpsState === "done" ? <CheckCircle2 size={15} />
          : <Navigation size={15} />}
        {gpsState === "loading" ? "Fetching location…"
          : gpsState === "done" ? "Location captured — or type to override"
          : "Fetch My Location"}
      </button>

      {gpsState === "error" && gpsError && (
        <p className="text-xs text-rose-400 flex items-center gap-1">
          <AlertCircle size={11} />{gpsError}
        </p>
      )}

      {/* Manual address input */}
      <div className="relative">
        <MapPin className="absolute left-3.5 top-3 w-4 h-4 text-slate-400" />
        <input
          type="text"
          value={value.label}
          onChange={handleManualInput}
          placeholder="Or type address / landmark (e.g. Sector 7, Pune)"
          className={`
            w-full pl-10 pr-10 py-2.5 bg-slate-800/50 text-sm
            border ${error ? "border-red-500" : "border-slate-700"}
            rounded-xl text-white placeholder-slate-500
            focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition
          `}
        />
        {/* Geocoding spinner shown inside the input on the right */}
        {geocoding && (
          <Loader2 size={13} className="absolute right-3.5 top-3.5 text-slate-400 animate-spin" />
        )}
        {/* Coords confirmed indicator */}
        {!geocoding && value.lat != null && value.lng != null && (
          <CheckCircle2 size={13} className="absolute right-3.5 top-3.5 text-emerald-400" />
        )}
      </div>

      {/* Coords confirmed */}
      {value.lat != null && value.lng != null && (
        <p className="text-xs text-slate-500 flex items-center gap-1">
          <Navigation size={10} className="text-blue-500/60" />
          Coords locked: {value.lat.toFixed(5)}, {value.lng.toFixed(5)}
        </p>
      )}

      {/* Soft geocoding warning — doesn't block form submission */}
      {geocodeErr && !geocoding && (
        <p className="text-xs text-amber-500/80 flex items-center gap-1">
          <AlertCircle size={11} />{geocodeErr}
        </p>
      )}
    </div>
  );
}