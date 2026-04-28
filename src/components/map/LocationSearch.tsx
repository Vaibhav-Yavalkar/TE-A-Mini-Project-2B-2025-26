import { useState, useEffect, useRef, useCallback } from "react";
import { Search, MapPin, Navigation, X, Loader2 } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { motion, AnimatePresence } from "framer-motion";
import { useRouting } from "@/hooks/useRouting";

interface LocationSearchProps {
  type: "start" | "end";
  value: string;
  onChange: (value: string) => void;
  onSelect?: (location: { lat: number; lng: number; name: string }) => void;
  onUseCurrentLocation?: () => void;
  isTracking?: boolean;
}

interface Suggestion {
  lat: number;
  lng: number;
  name: string;
  displayName: string;
}

const LocationSearch = ({
  type,
  value,
  onChange,
  onSelect,
  onUseCurrentLocation,
  isTracking = false,
}: LocationSearchProps) => {
  const [isFocused, setIsFocused] = useState(false);
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const { searchLocations, isSearching } = useRouting();
  const debounceRef = useRef<NodeJS.Timeout | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Debounced search
  const debouncedSearch = useCallback(
    async (query: string) => {
      if (query.length < 2) {
        setSuggestions([]);
        return;
      }

      const results = await searchLocations(query);
      setSuggestions(results);
    },
    [searchLocations]
  );

  useEffect(() => {
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
    }

    debounceRef.current = setTimeout(() => {
      debouncedSearch(value);
    }, 300);

    return () => {
      if (debounceRef.current) {
        clearTimeout(debounceRef.current);
      }
    };
  }, [value, debouncedSearch]);

  const handleInputChange = (newValue: string) => {
    onChange(newValue);
  };

  const handleSelect = (suggestion: Suggestion) => {
    onChange(suggestion.name);
    setSuggestions([]);
    setIsFocused(false);
    onSelect?.({
      lat: suggestion.lat,
      lng: suggestion.lng,
      name: suggestion.name,
    });
  };

  const handleClear = () => {
    onChange("");
    setSuggestions([]);
    inputRef.current?.focus();
  };

  const handleBlur = () => {
    // Delay to allow click on suggestion
    setTimeout(() => setIsFocused(false), 200);
  };

  const isStart = type === "start";

  return (
    <div className="relative">
      <div className="relative flex items-center gap-2">
        <div
          className={`w-3 h-3 rounded-full flex-shrink-0 ${
            isStart ? "bg-safe" : "bg-danger"
          } ${isTracking && isStart ? "animate-pulse" : ""}`}
        />
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <Input
            ref={inputRef}
            type="text"
            placeholder={isStart ? "Starting point" : "Destination"}
            value={value}
            onChange={(e) => handleInputChange(e.target.value)}
            onFocus={() => setIsFocused(true)}
            onBlur={handleBlur}
            className="pl-10 pr-10 bg-background"
          />
          {isSearching && isFocused && (
            <Loader2 className="absolute right-10 top-1/2 -translate-y-1/2 w-4 h-4 animate-spin text-muted-foreground" />
          )}
          {value && (
            <Button
              variant="ghost"
              size="icon"
              className="absolute right-1 top-1/2 -translate-y-1/2 h-7 w-7"
              onClick={handleClear}
            >
              <X className="w-3 h-3" />
            </Button>
          )}
        </div>
        {isStart && onUseCurrentLocation && (
          <Button
            variant={isTracking ? "secondary" : "ghost"}
            size="icon"
            onClick={onUseCurrentLocation}
            className={`flex-shrink-0 ${isTracking ? "text-safe" : ""}`}
            title={isTracking ? "Tracking location" : "Use current location"}
          >
            <Navigation className={`w-4 h-4 ${isTracking ? "animate-pulse" : ""}`} />
          </Button>
        )}
      </div>

      {/* Suggestions dropdown */}
      <AnimatePresence>
        {isFocused && suggestions.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="absolute z-50 left-5 right-0 mt-2 py-2 bg-card border border-border rounded-lg shadow-lg max-h-64 overflow-y-auto"
          >
            {suggestions.map((suggestion, index) => (
              <button
                key={`${suggestion.lat}-${suggestion.lng}-${index}`}
                onClick={() => handleSelect(suggestion)}
                className="w-full flex items-start gap-3 px-4 py-2.5 hover:bg-muted transition-colors text-left text-foreground"
              >
                <MapPin className="w-4 h-4 text-muted-foreground flex-shrink-0 mt-0.5" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium truncate">{suggestion.name}</p>
                  <p className="text-xs text-muted-foreground truncate">
                    {suggestion.displayName}
                  </p>
                </div>
              </button>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* No results message */}
      <AnimatePresence>
        {isFocused && value.length >= 2 && suggestions.length === 0 && !isSearching && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="absolute z-50 left-5 right-0 mt-2 p-4 bg-card border border-border rounded-lg shadow-lg text-center"
          >
            <p className="text-sm text-muted-foreground">No locations found</p>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default LocationSearch;
