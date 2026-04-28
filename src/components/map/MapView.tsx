// React-Leaflet v4 for React 18 compatibility
import { useEffect, useMemo } from "react";
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap, Circle } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

// Fix for default marker icons in React-Leaflet
import icon from "leaflet/dist/images/marker-icon.png";
import iconShadow from "leaflet/dist/images/marker-shadow.png";

const DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

L.Marker.prototype.options.icon = DefaultIcon;

// Custom marker icons
const createCustomIcon = (color: string, isUser = false) => {
  const size = isUser ? 20 : 24;
  return L.divIcon({
    className: "custom-marker",
    html: `
      <div style="
        width: ${size}px;
        height: ${size}px;
        background: ${color};
        border: 3px solid white;
        border-radius: 50%;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
        ${isUser ? "animation: pulse 2s infinite;" : ""}
      "></div>
      ${isUser ? `
        <style>
          @keyframes pulse {
            0%, 100% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.2); opacity: 0.8; }
          }
        </style>
      ` : ""}
    `,
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
  });
};

const startIcon = createCustomIcon("hsl(162, 72%, 50%)");
const endIcon = createCustomIcon("hsl(0, 84%, 60%)");
const userIcon = createCustomIcon("hsl(217, 91%, 60%)", true);
const accidentIcon = createCustomIcon("hsl(24, 95%, 53%)");

interface Location {
  lat: number;
  lng: number;
  name?: string;
}

interface RouteOption {
  type: "safe" | "fast" | "balanced";
  path: [number, number][];
  isSelected?: boolean;
}

interface AccidentIncident {
  id: string;
  title: string;
  link: string;
  publishedAt: string | null;
  lat: number;
  lng: number;
  confidence: number;
}

interface MapViewProps {
  startPoint?: Location | null;
  endPoint?: Location | null;
  routes?: RouteOption[];
  incidents?: AccidentIncident[];
  center?: [number, number];
  zoom?: number;
  userLocation?: Location | null;
}

// Component to handle map view updates and fit bounds
const MapUpdater = ({
  center,
  zoom,
  startPoint,
  endPoint,
  routes,
}: {
  center?: [number, number];
  zoom?: number;
  startPoint?: Location | null;
  endPoint?: Location | null;
  routes?: RouteOption[];
}) => {
  const map = useMap();

  useEffect(() => {
    // If we have routes, fit to the selected route bounds
    const selectedRoute = routes?.find((r) => r.isSelected);
    if (selectedRoute && selectedRoute.path.length > 0) {
      const bounds = L.latLngBounds(selectedRoute.path.map(([lat, lng]) => [lat, lng]));
      map.fitBounds(bounds, { padding: [50, 50], maxZoom: 16 });
      return;
    }

    // If we have both start and end points, fit to their bounds
    if (startPoint && endPoint) {
      const bounds = L.latLngBounds([
        [startPoint.lat, startPoint.lng],
        [endPoint.lat, endPoint.lng],
      ]);
      map.fitBounds(bounds, { padding: [50, 50], maxZoom: 16 });
      return;
    }

    // Otherwise, center on the provided center or single point
    if (center) {
      map.setView(center, zoom || 14, { animate: true });
    } else if (startPoint) {
      map.setView([startPoint.lat, startPoint.lng], zoom || 14, { animate: true });
    } else if (endPoint) {
      map.setView([endPoint.lat, endPoint.lng], zoom || 14, { animate: true });
    }
  }, [center, zoom, startPoint, endPoint, routes, map]);

  return null;
};

const MapView = ({
  startPoint,
  endPoint,
  routes = [],
  incidents = [],
  center = [19.2183, 72.9781], // Thane, India default
  zoom = 14,
  userLocation,
}: MapViewProps) => {
  const routeColors = useMemo(
    () => ({
      safe: "#22c55e", // green
      fast: "#3b82f6", // blue
      balanced: "#a855f7", // purple
    }),
    []
  );

  // Sort routes so selected one renders on top
  const sortedRoutes = useMemo(() => {
    return [...routes].sort((a, b) => {
      if (a.isSelected) return 1; // Selected renders last (on top)
      if (b.isSelected) return -1;
      return 0;
    });
  }, [routes]);

  return (
    <MapContainer
      center={center}
      zoom={zoom}
      className="w-full h-full rounded-xl"
      style={{ minHeight: "400px" }}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
      />

      <MapUpdater
        center={center}
        zoom={zoom}
        startPoint={startPoint}
        endPoint={endPoint}
        routes={routes}
      />

      {/* Draw routes - unselected first, selected on top */}
      {sortedRoutes.map((route) => (
        <Polyline
          key={route.type}
          positions={route.path}
          color={routeColors[route.type]}
          weight={route.isSelected ? 6 : 4}
          opacity={route.isSelected ? 1 : 0.3}
        />
      ))}

      {/* Accident markers */}
      {incidents.map((incident) => (
        <Marker key={incident.id} position={[incident.lat, incident.lng]} icon={accidentIcon}>
          <Popup>
            <div className="text-sm max-w-[220px]">
              <strong className="block mb-1">Accident Alert</strong>
              <p className="mb-1">{incident.title}</p>
              {incident.publishedAt && (
                <p className="text-xs text-muted-foreground mb-2">
                  {new Date(incident.publishedAt).toLocaleString()}
                </p>
              )}
              <a
                href={incident.link}
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs underline text-blue-500"
              >
                View source
              </a>
            </div>
          </Popup>
        </Marker>
      ))}

      {/* User location indicator */}
      {userLocation && (
        <>
          <Circle
            center={[userLocation.lat, userLocation.lng]}
            radius={30}
            pathOptions={{
              color: "hsl(217, 91%, 60%)",
              fillColor: "hsl(217, 91%, 60%)",
              fillOpacity: 0.2,
              weight: 1,
            }}
          />
          <Marker position={[userLocation.lat, userLocation.lng]} icon={userIcon}>
            <Popup>
              <div className="text-sm">
                <strong>Your Location</strong>
                {userLocation.name && <p>{userLocation.name}</p>}
              </div>
            </Popup>
          </Marker>
        </>
      )}

      {/* Start marker */}
      {startPoint && (
        <Marker position={[startPoint.lat, startPoint.lng]} icon={startIcon}>
          <Popup>
            <div className="text-sm">
              <strong>Start</strong>
              {startPoint.name && <p>{startPoint.name}</p>}
            </div>
          </Popup>
        </Marker>
      )}

      {/* End marker */}
      {endPoint && (
        <Marker position={[endPoint.lat, endPoint.lng]} icon={endIcon}>
          <Popup>
            <div className="text-sm">
              <strong>Destination</strong>
              {endPoint.name && <p>{endPoint.name}</p>}
            </div>
          </Popup>
        </Marker>
      )}
    </MapContainer>
  );
};

export default MapView;
