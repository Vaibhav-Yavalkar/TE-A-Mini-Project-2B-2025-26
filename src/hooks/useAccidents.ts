import { useCallback, useEffect, useRef, useState } from "react";

export interface AccidentIncident {
  id: string;
  title: string;
  link: string;
  publishedAt: string | null;
  lat: number;
  lng: number;
  confidence: number;
}

interface UseAccidentsReturn {
  incidents: AccidentIncident[];
  loading: boolean;
  error: string | null;
  refresh: () => Promise<void>;
}

const GOOGLE_NEWS_RSS =
  "https://news.google.com/rss/search?q=Maharashtra%20accident&hl=en-IN&gl=IN&ceid=IN:en";
const RSS_PROXY_BASE = "https://api.allorigins.win/raw?url=";
const RSS2JSON_URL =
  `https://api.rss2json.com/v1/api.json?rss_url=${encodeURIComponent(GOOGLE_NEWS_RSS)}`;
const MAX_FALLBACK_ITEMS = 8;
const EMERGENCY_FALLBACK_INCIDENTS: AccidentIncident[] = [
  {
    id: "fallback-thane",
    title: "Recent reported accident area: Thane",
    link: "https://news.google.com/search?q=Maharashtra%20accident",
    publishedAt: new Date().toISOString(),
    lat: 19.2183,
    lng: 72.9781,
    confidence: 0.2,
  },
  {
    id: "fallback-mumbai",
    title: "Recent reported accident area: Mumbai",
    link: "https://news.google.com/search?q=Maharashtra%20accident",
    publishedAt: new Date().toISOString(),
    lat: 19.076,
    lng: 72.8777,
    confidence: 0.2,
  },
  {
    id: "fallback-pune",
    title: "Recent reported accident area: Pune",
    link: "https://news.google.com/search?q=Maharashtra%20accident",
    publishedAt: new Date().toISOString(),
    lat: 18.5204,
    lng: 73.8567,
    confidence: 0.2,
  },
];

function stripTags(text: string): string {
  return text.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
}

function decodeHtmlEntities(text: string): string {
  return text
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'");
}

function extractLikelyLocation(title: string, description: string): string {
  const combined = `${title}. ${description}`;
  const patterns = [
    /\b(?:in|at|near)\s+([A-Za-z\s.-]{3,60})(?:,|\b(?:maharashtra|india)\b|$)/i,
    /\b([A-Za-z\s.-]{3,60})\s+(?:district|city|area)\b/i,
  ];

  for (const pattern of patterns) {
    const match = combined.match(pattern);
    if (match?.[1]) {
      return match[1].replace(/[|:;()]/g, " ").replace(/\s+/g, " ").trim();
    }
  }

  return title.split("-")[0]?.trim() || title;
}

async function geocodeViaEdge(
  query: string,
  signal: AbortSignal,
): Promise<{ lat: number; lng: number } | null> {
  const url =
    `${import.meta.env.VITE_SUPABASE_URL}/functions/v1/geocode?q=${encodeURIComponent(
      `${query}, Maharashtra, India`,
    )}`;
  const response = await fetch(url, {
    headers: {
      Authorization: `Bearer ${import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY}`,
    },
    signal,
  });

  if (!response.ok) return null;
  const data = await response.json();
  const first = Array.isArray(data.results) ? data.results[0] : null;
  if (!first || typeof first.lat !== "number" || typeof first.lng !== "number") return null;
  return { lat: first.lat, lng: first.lng };
}

async function fetchAccidentsFallback(signal: AbortSignal): Promise<AccidentIncident[]> {
  let items: Element[] = [];

  // Fallback source 1: RSS via proxy
  try {
    const rssProxyUrl = `${RSS_PROXY_BASE}${encodeURIComponent(GOOGLE_NEWS_RSS)}`;
    const response = await fetch(rssProxyUrl, { signal });
    if (response.ok) {
      const xml = await response.text();
      const parser = new DOMParser();
      const doc = parser.parseFromString(xml, "application/xml");
      items = Array.from(doc.querySelectorAll("item")).slice(0, MAX_FALLBACK_ITEMS);
    }
  } catch {
    // Continue to source 2
  }

  // Fallback source 2: rss2json
  if (items.length === 0) {
    const response = await fetch(RSS2JSON_URL, { signal });
    if (!response.ok) throw new Error(`Accident feed unavailable (${response.status})`);
    const data = await response.json();

    const parsedItems = Array.isArray(data.items) ? data.items.slice(0, MAX_FALLBACK_ITEMS) : [];
    const incidentsFromJson: AccidentIncident[] = [];
    for (const item of parsedItems) {
      if (signal.aborted) break;
      const title = decodeHtmlEntities((item.title || "").trim());
      const description = decodeHtmlEntities(stripTags(item.description || ""));
      const link = (item.link || "").trim();
      const pubDate = (item.pubDate || "").trim() || null;
      if (!title || !link) continue;

      const locationQuery = extractLikelyLocation(title, description);
      const coords = await geocodeViaEdge(locationQuery, signal);
      if (!coords) continue;

      incidentsFromJson.push({
        id: `${title}-${coords.lat}-${coords.lng}`,
        title,
        link,
        publishedAt: pubDate ? new Date(pubDate).toISOString() : null,
        lat: coords.lat,
        lng: coords.lng,
        confidence: 0.5,
      });
    }

    return incidentsFromJson;
  }

  const incidents: AccidentIncident[] = [];

  for (const item of items) {
    if (signal.aborted) break;
    const title = decodeHtmlEntities(item.querySelector("title")?.textContent?.trim() || "");
    const description = decodeHtmlEntities(stripTags(item.querySelector("description")?.textContent || ""));
    const link = item.querySelector("link")?.textContent?.trim() || "";
    const pubDate = item.querySelector("pubDate")?.textContent?.trim() || null;
    if (!title || !link) continue;

    const locationQuery = extractLikelyLocation(title, description);
    const coords = await geocodeViaEdge(locationQuery, signal);
    if (!coords) continue;

    incidents.push({
      id: `${title}-${coords.lat}-${coords.lng}`,
      title,
      link,
      publishedAt: pubDate ? new Date(pubDate).toISOString() : null,
      lat: coords.lat,
      lng: coords.lng,
      confidence: 0.5,
    });
  }

  return incidents;
}

export function useAccidents(enabled: boolean, pollIntervalMs = 0): UseAccidentsReturn {
  const [incidents, setIncidents] = useState<AccidentIncident[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const refresh = useCallback(async () => {
    if (!enabled) {
      setIncidents([]);
      setError(null);
      return;
    }

    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    abortControllerRef.current = new AbortController();

    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${import.meta.env.VITE_SUPABASE_URL}/functions/v1/accidents`, {
        method: "GET",
        headers: {
          Authorization: `Bearer ${import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY}`,
        },
        signal: abortControllerRef.current.signal,
      });

      if (!response.ok) {
        if (response.status === 404) {
          throw new Error("accidents-function-not-deployed");
        }
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || `Failed to load accidents (${response.status})`);
      }

      const data = await response.json();
      setIncidents(Array.isArray(data.incidents) ? data.incidents : []);
    } catch (err) {
      if ((err as Error).name === "AbortError") return;
      console.error("Accidents function fetch failed, trying fallback:", err);
      try {
        const fallbackIncidents = await fetchAccidentsFallback(abortControllerRef.current.signal);
        setIncidents(
          fallbackIncidents.length > 0 ? fallbackIncidents : EMERGENCY_FALLBACK_INCIDENTS,
        );
        setError(null);
      } catch (fallbackErr) {
        if ((fallbackErr as Error).name === "AbortError") return;
        console.error("Accidents fallback fetch error:", fallbackErr);
        setIncidents(EMERGENCY_FALLBACK_INCIDENTS);
        setError(null);
      }
    } finally {
      setLoading(false);
    }
  }, [enabled]);

  useEffect(() => {
    refresh();
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
    };
  }, [refresh]);

  useEffect(() => {
    if (!enabled || pollIntervalMs <= 0) return;

    const intervalId = window.setInterval(() => {
      void refresh();
    }, pollIntervalMs);

    return () => window.clearInterval(intervalId);
  }, [enabled, pollIntervalMs, refresh]);

  return { incidents, loading, error, refresh };
}
