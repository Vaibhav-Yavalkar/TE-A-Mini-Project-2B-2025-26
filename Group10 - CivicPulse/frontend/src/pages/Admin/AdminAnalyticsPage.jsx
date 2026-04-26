// pages/Admin/AdminAnalyticsPage.jsx
//
// Data sources:
//   GET /issues?limit=500   — full issue list for all charts
//   GET /issues/heatmap     — { points: [{lat, lng, weight}] }
//
// Map: Leaflet + leaflet.heat loaded from CDN at runtime (no npm install)
// Charts: Recharts (already available in React environment)

import { useState, useEffect, useRef, useCallback } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from "recharts";
import AppBackground from "../../components/AppBackground";
import Navbar        from "../../components/Navbar";
import { useAuth }   from "../../hooks/useAuth";
import { getIssues } from "../../services/issueService";
import api           from "../../services/api";
import {
  AlertCircle, Clock, CheckCircle2, ArrowBigUp,
  RefreshCw, Rss, User, TrendingUp, MapPin,
} from "lucide-react";
import { formatDistanceToNow, parseISO } from "date-fns";

// ── Colour palette (consistent across charts) ─────────────────────────────────
const DEPT_COLORS = [
  "#3b82f6","#8b5cf6","#10b981","#f59e0b",
  "#f43f5e","#06b6d4","#a855f7","#84cc16",
];
const STATUS_COLORS = {
  Pending:       "#f97316",
  "In Progress": "#3b82f6",
  Resolved:      "#10b981",
};
const URGENCY_COLORS = {
  Low: "#64748b", Medium: "#eab308", High: "#f97316", Critical: "#f43f5e",
};
const SOURCE_COLORS = {
  user_reported: "#3b82f6",
  reddit:        "#f97316",
  twitter:       "#06b6d4",
  facebook:      "#8b5cf6",
};

// ── Small helpers ─────────────────────────────────────────────────────────────
function kv(obj) {
  return Object.entries(obj).map(([name, value]) => ({ name, value }));
}

function Skeleton({ className }) {
  return <div className={`rounded-xl bg-slate-800/60 animate-pulse ${className}`} />;
}

// ── KPI card ──────────────────────────────────────────────────────────────────
function KpiCard({ icon: Icon, label, value, sub, color, loading }) {
  return (
    <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl p-5 flex items-center gap-4">
      <div className={`w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 ${color}`}>
        <Icon size={18} />
      </div>
      <div className="min-w-0">
        <p className="text-xs text-slate-500 font-medium mb-0.5">{label}</p>
        {loading
          ? <Skeleton className="w-16 h-7 mt-1" />
          : <p className="text-2xl font-bold text-white leading-tight">{value}</p>
        }
        {sub && !loading && <p className="text-xs text-slate-600 mt-0.5">{sub}</p>}
      </div>
    </div>
  );
}

// ── Custom recharts tooltip ───────────────────────────────────────────────────
function ChartTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-xl px-3 py-2 shadow-xl text-xs">
      {label && <p className="text-slate-400 mb-1">{label}</p>}
      {payload.map((p, i) => (
        <p key={i} style={{ color: p.fill || p.color }}>
          {p.name ?? p.dataKey}: <span className="font-semibold text-white">{p.value}</span>
        </p>
      ))}
    </div>
  );
}

// ── Leaflet heatmap ───────────────────────────────────────────────────────────
// India bounding box — map cannot pan outside this
const INDIA_BOUNDS = [[6.5, 68.0], [37.5, 97.5]];
const INDIA_CENTER = [22.5937, 80.9629];

function HeatMap({ points, loading }) {
  const mapRef     = useRef(null);
  const mapObjRef  = useRef(null);
  const heatLayRef = useRef(null);
  const readyRef   = useRef(false); // true once scripts + map are fully initialised

  // ── Single unified flow: load scripts → init map → draw heat ─────────────
  // Keeping everything in one effect eliminates the race condition where
  // the heat-layer effect runs before leaflet.heat has finished loading.
  useEffect(() => {
    if (!mapRef.current) return;
    let destroyed = false;

    const loadScripts = () => new Promise((resolve, reject) => {
      if (window.L && window.L.heatLayer) return resolve();

      if (!document.getElementById("leaflet-css")) {
        const link = document.createElement("link");
        link.id    = "leaflet-css";
        link.rel   = "stylesheet";
        link.href  = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css";
        document.head.appendChild(link);
      }

      const appendScript = (src) => new Promise((res, rej) => {
        const s  = document.createElement("script");
        s.src    = src;
        s.onload = res;
        s.onerror = rej;
        document.head.appendChild(s);
      });

      const leafletReady = window.L
        ? Promise.resolve()
        : appendScript("https://unpkg.com/leaflet@1.9.4/dist/leaflet.js");

      leafletReady
        .then(() => window.L?.heatLayer
          ? Promise.resolve()
          : appendScript("https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js")
        )
        .then(resolve)
        .catch(reject);
    });

    loadScripts().then(() => {
      if (destroyed || !mapRef.current) return;

      const L = window.L;

      // Destroy any previous instance left on this DOM node
      if (mapObjRef.current) {
        mapObjRef.current.remove();
        mapObjRef.current = null;
      }

      const map = L.map(mapRef.current, {
        zoomControl:       true,
        scrollWheelZoom:   true,
        // Lock map to India — user cannot pan to rest of world
        maxBounds:         INDIA_BOUNDS,
        maxBoundsViscosity: 1.0,
        minZoom:           4,
        maxZoom:           14,
      });

      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "© OpenStreetMap contributors",
        maxZoom: 14,
      }).addTo(map);

      map.setView(INDIA_CENTER, 5);
      mapObjRef.current = map;
      readyRef.current  = true;

      // Draw heat immediately if points already arrived
      if (points.length > 0) drawHeat(L, map, points);
    }).catch(console.error);

    return () => {
      destroyed = false;
      readyRef.current = false;
      if (mapObjRef.current) {
        mapObjRef.current.remove();
        mapObjRef.current = null;
      }
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // run once on mount only

  // ── Draw / redraw heat layer ──────────────────────────────────────────────
  function drawHeat(L, map, pts) {
    if (heatLayRef.current) {
      map.removeLayer(heatLayRef.current);
      heatLayRef.current = null;
    }
    if (!pts.length) return;

    const latlngs = pts.map(p => [p.lat, p.lng, p.weight ?? 1]);
    heatLayRef.current = L.heatLayer(latlngs, {
      radius:   30,
      blur:     22,
      minOpacity: 0.5,
      max:      Math.max(...pts.map(p => p.weight ?? 1), 1),
      gradient: { 0.2: "#3b82f6", 0.5: "#8b5cf6", 0.8: "#f59e0b", 1.0: "#f43f5e" },
    }).addTo(map);
  }

  // ── Re-draw when points change (after map is ready) ───────────────────────
  useEffect(() => {
    const L   = window.L;
    const map = mapObjRef.current;
    if (!readyRef.current || !L || !map) return;
    drawHeat(L, map, points);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [points]);

  return (
    <div className="relative w-full h-full rounded-2xl overflow-hidden">
      {loading && (
        <div className="absolute inset-0 z-10 flex items-center justify-center bg-slate-900/80 rounded-2xl">
          <RefreshCw size={22} className="text-slate-500 animate-spin" />
        </div>
      )}
      {!loading && points.length === 0 && (
        <div className="absolute inset-0 z-10 flex flex-col items-center justify-center bg-slate-900/80 rounded-2xl text-center gap-2">
          <MapPin size={24} className="text-slate-600" />
          <p className="text-sm text-slate-500">No geo-tagged issues yet.</p>
          <p className="text-xs text-slate-600">Issues need GPS coordinates to appear on the heatmap.</p>
        </div>
      )}
      <div ref={mapRef} style={{ width: "100%", height: "100%" }} />
    </div>
  );
}

// ── Recent issues table ───────────────────────────────────────────────────────
const STATUS_PILL = {
  Pending:       "bg-orange-500/10 text-orange-400 border-orange-500/20",
  "In Progress": "bg-blue-500/10   text-blue-400   border-blue-500/20",
  Resolved:      "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
};
const URGENCY_DOT = {
  Low: "bg-slate-400", Medium: "bg-yellow-400", High: "bg-orange-400", Critical: "bg-rose-500",
};

function RecentTable({ issues, loading }) {
  if (loading) return (
    <div className="space-y-2">
      {[1,2,3,4,5].map(i => <Skeleton key={i} className="h-12 w-full" />)}
    </div>
  );
  if (!issues.length) return (
    <p className="text-sm text-slate-600 text-center py-8">No issues yet.</p>
  );
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-slate-800/60">
            {["Issue", "Reporter", "Department", "Urgency", "Status", "Time"].map(h => (
              <th key={h} className="text-left text-xs text-slate-600 font-semibold pb-3 pr-4 uppercase tracking-wider">{h}</th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/40">
          {issues.map(issue => (
            <tr key={issue.id} className="hover:bg-slate-800/20 transition-colors">
              <td className="py-3 pr-4 max-w-[200px]">
                <div className="flex items-center gap-2">
                  <div className={`w-1.5 h-1.5 rounded-full flex-shrink-0 ${URGENCY_DOT[issue.urgency] ?? "bg-slate-500"}`} />
                  <span className="text-slate-300 truncate text-xs">{issue.description}</span>
                </div>
              </td>
              <td className="py-3 pr-4 text-xs text-slate-400 whitespace-nowrap">{issue.username}</td>
              <td className="py-3 pr-4 text-xs text-slate-400 whitespace-nowrap">{issue.department ?? "—"}</td>
              <td className="py-3 pr-4">
                <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${
                  issue.urgency === "Critical" ? "bg-rose-500/10 text-rose-400" :
                  issue.urgency === "High"     ? "bg-orange-500/10 text-orange-400" :
                  issue.urgency === "Medium"   ? "bg-yellow-500/10 text-yellow-400" :
                                                 "bg-slate-700/60 text-slate-400"
                }`}>{issue.urgency}</span>
              </td>
              <td className="py-3 pr-4">
                <span className={`text-xs font-medium px-2 py-0.5 rounded-full border ${STATUS_PILL[issue.status] ?? ""}`}>
                  {issue.status}
                </span>
              </td>
              <td className="py-3 text-xs text-slate-500 whitespace-nowrap">
                {issue.created_at ? formatDistanceToNow(parseISO(issue.created_at), { addSuffix: true }) : "—"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// ── Page ──────────────────────────────────────────────────────────────────────
export default function AdminAnalyticsPage() {
  const { user, role } = useAuth();

  const [issues,       setIssues]       = useState([]);
  const [heatPoints,   setHeatPoints]   = useState([]);
  const [loading,      setLoading]      = useState(true);
  const [heatLoading,  setHeatLoading]  = useState(true);

  const fetchAll = useCallback(async () => {
    setLoading(true);
    setHeatLoading(true);
    try {
      const [issuesRes, heatRes] = await Promise.all([
        getIssues({ limit: 500, sort_by: "newest" }),
        api.get("/issues/heatmap"),
      ]);
      setIssues(issuesRes.data.issues ?? []);
      setHeatPoints(heatRes.data.points ?? []);
    } catch {
      // partial data is fine — charts just show 0s
    } finally {
      setLoading(false);
      setHeatLoading(false);
    }
  }, []);

  useEffect(() => { fetchAll(); }, [fetchAll]);

  // ── Derived stats ──────────────────────────────────────────────────────────
  const total      = issues.length;
  const pending    = issues.filter(i => i.status === "Pending").length;
  const inProgress = issues.filter(i => i.status === "In Progress").length;
  const resolved   = issues.filter(i => i.status === "Resolved").length;
  const upvotes    = issues.reduce((s, i) => s + (i.upvotes ?? 0), 0);
  const resolveRate = total > 0 ? Math.round((resolved / total) * 100) : 0;
  const geoTagged  = heatPoints.length;

  // Chart data
  const deptData = Object.entries(
    issues.reduce((acc, i) => { if (i.department) acc[i.department] = (acc[i.department] ?? 0) + 1; return acc; }, {})
  ).map(([name, value]) => ({ name, value })).sort((a, b) => b.value - a.value);

  const statusData  = kv({ Pending: pending, "In Progress": inProgress, Resolved: resolved });
  const urgencyData = kv(
    issues.reduce((acc, i) => { if (i.urgency) acc[i.urgency] = (acc[i.urgency] ?? 0) + 1; return acc; }, {})
  );
  const sourceData = Object.entries(
    issues.reduce((acc, i) => {
      const s = i.source ?? "user_reported";
      acc[s] = (acc[s] ?? 0) + 1;
      return acc;
    }, {})
  ).map(([name, value]) => ({ name, value }));

  const recentIssues = issues.slice(0, 10);

  return (
    <AppBackground>
      <div className="flex h-screen overflow-hidden text-white font-sans">
        <Navbar role={role} user={user} />

        <main className="flex-1 overflow-y-auto">

          {/* ── Page header ─────────────────────────────────────────── */}
          <div className="flex items-center justify-between px-8 pt-8 pb-6 border-b border-slate-800/60">
            <div>
              <h1 className="text-2xl font-bold text-white tracking-tight">Analytics</h1>
              <p className="text-sm text-slate-500 mt-0.5">Platform-wide issue intelligence</p>
            </div>
            <button
              onClick={fetchAll}
              disabled={loading}
              className="flex items-center gap-2 px-4 py-2 rounded-xl border border-slate-700 text-sm text-slate-400 hover:text-white hover:border-slate-600 transition disabled:opacity-40"
            >
              <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
              Refresh
            </button>
          </div>

          <div className="px-8 py-6 space-y-6">

            {/* ── KPI strip ──────────────────────────────────────────── */}
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
              <KpiCard icon={AlertCircle}  label="Total Issues"   value={total}          color="bg-slate-700/60 text-slate-300"   loading={loading} />
              <KpiCard icon={Clock}        label="Pending"        value={pending}        color="bg-orange-500/15 text-orange-400" loading={loading} />
              <KpiCard icon={TrendingUp}   label="In Progress"    value={inProgress}     color="bg-blue-500/15 text-blue-400"     loading={loading} />
              <KpiCard icon={CheckCircle2} label="Resolved"       value={`${resolveRate}%`} sub={`${resolved} issues`} color="bg-emerald-500/15 text-emerald-400" loading={loading} />
              <KpiCard icon={ArrowBigUp}   label="Total Upvotes"  value={upvotes}        color="bg-violet-500/15 text-violet-400" loading={loading} />
              <KpiCard icon={MapPin}       label="Geo-tagged"     value={geoTagged}      sub="on heatmap" color="bg-cyan-500/15 text-cyan-400" loading={loading} />
            </div>

            {/* ── Heatmap ────────────────────────────────────────────── */}
            <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl overflow-hidden">
              <div className="flex items-center justify-between px-6 py-4 border-b border-slate-800/60">
                <div>
                  <h2 className="text-sm font-semibold text-slate-200">Issue Heatmap</h2>
                  <p className="text-xs text-slate-500 mt-0.5">
                    {heatLoading ? "Loading…" : `${geoTagged} geo-tagged issues — brighter = more activity`}
                  </p>
                </div>
                <div className="flex items-center gap-2 text-xs text-slate-500">
                  <span className="w-3 h-3 rounded-full bg-blue-500 inline-block" /> Low
                  <span className="w-3 h-3 rounded-full bg-purple-500 inline-block ml-1" /> Medium
                  <span className="w-3 h-3 rounded-full bg-yellow-400 inline-block ml-1" /> High
                  <span className="w-3 h-3 rounded-full bg-rose-500 inline-block ml-1" /> Critical
                </div>
              </div>
              <div style={{ height: 420 }} className="relative">
                <HeatMap points={heatPoints} loading={heatLoading} />
              </div>
            </div>

            {/* ── Charts row ─────────────────────────────────────────── */}
            <div className="grid md:grid-cols-3 gap-4">

              {/* Department bar chart */}
              <div className="md:col-span-2 bg-slate-900/80 border border-slate-800/80 rounded-2xl p-6">
                <h2 className="text-sm font-semibold text-slate-200 mb-5">Issues by Department</h2>
                {loading ? <Skeleton className="h-52 w-full" /> : (
                  <ResponsiveContainer width="100%" height={210}>
                    <BarChart data={deptData} margin={{ top: 0, right: 0, bottom: 40, left: 0 }}>
                      <XAxis
                        dataKey="name"
                        tick={{ fontSize: 10, fill: "#64748b" }}
                        angle={-35}
                        textAnchor="end"
                        interval={0}
                      />
                      <YAxis tick={{ fontSize: 10, fill: "#64748b" }} allowDecimals={false} />
                      <Tooltip content={<ChartTooltip />} cursor={{ fill: "rgba(148,163,184,0.05)" }} />
                      <Bar dataKey="value" radius={[4,4,0,0]}>
                        {deptData.map((_, i) => (
                          <Cell key={i} fill={DEPT_COLORS[i % DEPT_COLORS.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </div>

              {/* Status donut */}
              <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl p-6">
                <h2 className="text-sm font-semibold text-slate-200 mb-5">Status Distribution</h2>
                {loading ? <Skeleton className="h-52 w-full" /> : (
                  <ResponsiveContainer width="100%" height={210}>
                    <PieChart>
                      <Pie
                        data={statusData}
                        cx="50%" cy="45%"
                        innerRadius={55} outerRadius={80}
                        paddingAngle={3}
                        dataKey="value"
                      >
                        {statusData.map((entry, i) => (
                          <Cell key={i} fill={STATUS_COLORS[entry.name] ?? "#64748b"} />
                        ))}
                      </Pie>
                      <Tooltip content={<ChartTooltip />} />
                      <Legend
                        iconType="circle" iconSize={8}
                        formatter={v => <span style={{ color: "#94a3b8", fontSize: 11 }}>{v}</span>}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>

            {/* ── Second charts row ──────────────────────────────────── */}
            <div className="grid md:grid-cols-2 gap-4">

              {/* Urgency bar */}
              <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl p-6">
                <h2 className="text-sm font-semibold text-slate-200 mb-5">Issues by Urgency</h2>
                {loading ? <Skeleton className="h-40 w-full" /> : (
                  <ResponsiveContainer width="100%" height={160}>
                    <BarChart data={["Low","Medium","High","Critical"].map(u => ({
                      name: u,
                      value: urgencyData.find(d => d.name === u)?.value ?? 0,
                    }))} margin={{ top: 0, right: 0, bottom: 0, left: 0 }}>
                      <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#64748b" }} />
                      <YAxis tick={{ fontSize: 11, fill: "#64748b" }} allowDecimals={false} />
                      <Tooltip content={<ChartTooltip />} cursor={{ fill: "rgba(148,163,184,0.05)" }} />
                      <Bar dataKey="value" radius={[4,4,0,0]}>
                        {["Low","Medium","High","Critical"].map((u, i) => (
                          <Cell key={i} fill={URGENCY_COLORS[u]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </div>

              {/* Source donut */}
              <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl p-6">
                <h2 className="text-sm font-semibold text-slate-200 mb-1">Issue Sources</h2>
                <p className="text-xs text-slate-600 mb-4">User-reported vs ingested from social platforms</p>
                {loading ? <Skeleton className="h-40 w-full" /> : (
                  <ResponsiveContainer width="100%" height={160}>
                    <PieChart>
                      <Pie
                        data={sourceData}
                        cx="50%" cy="50%"
                        outerRadius={65}
                        paddingAngle={3}
                        dataKey="value"
                        label={({ name, percent }) =>
                          `${name === "user_reported" ? "User" : name} ${(percent * 100).toFixed(0)}%`
                        }
                        labelLine={false}
                      >
                        {sourceData.map((entry, i) => (
                          <Cell key={i} fill={SOURCE_COLORS[entry.name] ?? DEPT_COLORS[i % DEPT_COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip content={<ChartTooltip />} />
                    </PieChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>

            {/* ── Recent issues table ─────────────────────────────────── */}
            <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl p-6">
              <div className="flex items-center justify-between mb-5">
                <h2 className="text-sm font-semibold text-slate-200">Recent Issues</h2>
                <span className="text-xs text-slate-500">Last 10 of {total}</span>
              </div>
              <RecentTable issues={recentIssues} loading={loading} />
            </div>

          </div>
        </main>
      </div>
    </AppBackground>
  );
}