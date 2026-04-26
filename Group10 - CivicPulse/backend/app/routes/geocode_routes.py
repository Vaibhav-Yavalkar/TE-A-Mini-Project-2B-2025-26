# Proxies geocoding requests through our backend so:
#   1. No third-party API keys are ever exposed to the client.
#   2. We can swap the geocoding provider later in one place.
#
# Uses Nominatim (OpenStreetMap) — free, no API key required.
# Nominatim requires a unique User-Agent identifying your app.
# Set NOMINATIM_USER_AGENT in your .env (e.g. "civicpulse-app/1.0")

import os
import httpx
from fastapi import APIRouter, Query, HTTPException

router = APIRouter(prefix="/geocode", tags=["Geocoding"])

NOMINATIM_BASE  = "https://nominatim.openstreetmap.org"
USER_AGENT      = os.getenv("NOMINATIM_USER_AGENT", "civicpulse-app/1.0")
HEADERS         = {"User-Agent": USER_AGENT}


# ── Reverse geocoding ─────────────────────────────────────────────────────────

@router.get("/reverse")
async def reverse_geocode(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
):
    """
    Converts GPS coordinates → human-readable address label.
    Called by locationService.js after fetchGPSCoords() succeeds.
    Returns: { label: "Sector 7, Pune, Maharashtra, India" }
    """
    async with httpx.AsyncClient(headers=HEADERS) as client:
        resp = await client.get(
            f"{NOMINATIM_BASE}/reverse",
            params={"lat": lat, "lon": lng, "format": "json"},
        )

    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Geocoding service unavailable.")

    data        = resp.json()
    address     = data.get("address", {})

    # Build a concise label: neighbourhood/suburb + city + state
    parts = [
        address.get("neighbourhood")  or address.get("suburb") or address.get("village"),
        address.get("city")           or address.get("town")   or address.get("county"),
        address.get("state"),
    ]
    label = ", ".join(p for p in parts if p) or data.get("display_name", f"{lat}, {lng}")

    return {"label": label, "lat": lat, "lng": lng}


# ── Forward geocoding ─────────────────────────────────────────────────────────

@router.get("/forward")
async def forward_geocode(
    address: str = Query(..., description="Address string to geocode"),
):
    """
    Converts a typed address string → { lat, lng, label }.
    Not used by the current form, but available for the heatmap
    and authority dashboard when searching by area.
    """
    async with httpx.AsyncClient(headers=HEADERS) as client:
        resp = await client.get(
            f"{NOMINATIM_BASE}/search",
            params={"q": address, "format": "json", "limit": 1},
        )

    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Geocoding service unavailable.")

    results = resp.json()
    if not results:
        raise HTTPException(status_code=404, detail="Address not found.")

    top = results[0]
    return {
        "lat":   float(top["lat"]),
        "lng":   float(top["lon"]),
        "label": top.get("display_name", address),
    }