// Derives all profile data from:
//   - useAuth()     → JWT payload: { username, role }
//   - getMyIssues() → full issue list for stats + recent posts
//
// No /me endpoint required.

import { useState, useEffect } from "react";
import { useNavigate, Link }   from "react-router-dom";
import AppBackground           from "../../components/AppBackground";
import Navbar                  from "../../components/Navbar";
import { useAuth }             from "../../hooks/useAuth";
import { getMyIssues }         from "../../services/issueService";
import {
  ShieldCheck, CalendarDays, FileText,
  ArrowBigUp, CheckCircle2, Clock3, LogOut,
  AlertCircle, TrendingUp, ChevronRight, MapPin,
} from "lucide-react";
import { formatDistanceToNow, parseISO } from "date-fns";

// ── Helpers ───────────────────────────────────────────────────────────────────

const GRADIENTS = [
  ["#3b82f6","#6366f1"], ["#8b5cf6","#a855f7"],
  ["#10b981","#14b8a6"], ["#f43f5e","#ec4899"],
  ["#f59e0b","#f97316"], ["#06b6d4","#0ea5e9"],
];
function avatarGradient(name = "") {
  return GRADIENTS[(name.charCodeAt(0) || 0) % GRADIENTS.length];
}
function getInitials(name = "") {
  return name.split(" ").map(w => w[0] ?? "").join("").toUpperCase().slice(0, 2) || "?";
}

const STATUS_BAR = {
  Pending:       { bar: "bg-orange-400", text: "text-orange-400",  badge: "bg-orange-400/10  border-orange-400/20"  },
  "In Progress": { bar: "bg-blue-400",   text: "text-blue-400",    badge: "bg-blue-400/10    border-blue-400/20"    },
  Resolved:      { bar: "bg-emerald-400",text: "text-emerald-400", badge: "bg-emerald-400/10 border-emerald-400/20" },
};
const URGENCY_DOT = {
  Low: "bg-slate-400", Medium: "bg-yellow-400", High: "bg-orange-400", Critical: "bg-rose-500",
};

function Skeleton({ className }) {
  return <span className={`inline-block rounded-lg bg-slate-800/80 animate-pulse ${className}`} />;
}

// ── Page ──────────────────────────────────────────────────────────────────────
export default function CitizenProfilePage() {
  const navigate       = useNavigate();
  const { user, role } = useAuth();  // decoded from JWT in localStorage

  const [issues,  setIssues]  = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getMyIssues({ limit: 100, sort_by: "newest" })
      .then(res => setIssues(res.data.issues ?? []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    navigate("/login");
  };

  // ── Stats ─────────────────────────────────────────────────────────────────
  const name    = user?.username ?? "—";
  const total   = issues.length;
  const resolved = issues.filter(i => i.status === "Resolved").length;
  const pending  = issues.filter(i => i.status === "Pending").length;
  const inProg   = issues.filter(i => i.status === "In Progress").length;
  const upvotes  = issues.reduce((s, i) => s + (i.upvotes ?? 0), 0);
  const resolveRate = total > 0 ? Math.round((resolved / total) * 100) : 0;

  const recentIssues = issues.slice(0, 3);

  const deptCounts = issues.reduce((acc, i) => {
    if (i.department) acc[i.department] = (acc[i.department] ?? 0) + 1;
    return acc;
  }, {});
  const topDepts = Object.entries(deptCounts).sort((a, b) => b[1] - a[1]).slice(0, 4);

  const [gFrom, gTo] = avatarGradient(name);

  // ── Render ────────────────────────────────────────────────────────────────
  return (
    <AppBackground>
      <div className="flex h-screen overflow-hidden text-white font-sans">
        <Navbar role={role} user={user} />

        <main className="flex-1 overflow-y-auto">

          {/* ── Hero ──────────────────────────────────────────────────── */}
          <div className="relative px-8 pt-10 pb-24 overflow-hidden"
            style={{
              background: "linear-gradient(135deg, rgba(30,41,59,0.95), rgba(15,23,42,0.98))",
              borderBottom: "1px solid rgba(148,163,184,0.08)",
            }}
          >
            {/* Glow */}
            <div className="absolute top-0 left-0 w-[500px] h-[300px] pointer-events-none"
              style={{ background: `radial-gradient(ellipse at 80px 80px, ${gFrom}22 0%, transparent 65%)` }}
            />

            <div className="relative flex items-end gap-6 flex-wrap">
              {/* Avatar */}
              <div style={{
                width: 88, height: 88, flexShrink: 0,
                background: `linear-gradient(135deg, ${gFrom}, ${gTo})`,
                borderRadius: "50%", display: "flex", alignItems: "center",
                justifyContent: "center", fontSize: 32, fontWeight: 800, color: "#fff",
                boxShadow: `0 0 0 4px rgba(15,23,42,1), 0 0 0 6px ${gFrom}55`,
              }}>
                {getInitials(name)}
                {/* Online dot */}
                <span style={{
                  position: "absolute", bottom: 4, right: 4,
                  width: 14, height: 14, borderRadius: "50%",
                  background: "#34d399", border: "2px solid #020617",
                }} />
              </div>

              <div className="flex-1 min-w-0 pb-1">
                <h1 className="text-3xl font-bold tracking-tight text-white leading-none mb-2">
                  {name}
                </h1>
                <div className="flex items-center gap-2.5 flex-wrap">
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full bg-blue-500/15 text-blue-400 border border-blue-500/25 capitalize">
                    <ShieldCheck size={11} />{role ?? "citizen"}
                  </span>
                  <span className="text-xs text-slate-500 flex items-center gap-1.5">
                    <CalendarDays size={11} />
                    {loading
                      ? "Loading…"
                      : total > 0 && issues[issues.length - 1]?.created_at
                        ? `Active since ${new Date(issues[issues.length - 1].created_at).getFullYear()}`
                        : "New member"
                    }
                  </span>
                </div>
              </div>

              {/* Sign out */}
              <button
                onClick={handleLogout}
                className="flex-shrink-0 flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium border border-slate-700 text-slate-400 hover:text-rose-400 hover:border-rose-500/40 hover:bg-rose-500/5 transition-all duration-150"
              >
                <LogOut size={14} /> Sign out
              </button>
            </div>
          </div>

          {/* ── Content — overlaps hero ────────────────────────────────── */}
          <div className="px-8 -mt-12 pb-10 space-y-4">

            {/* Stat cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[
                { label: "Total Reports",    value: total,         icon: FileText,     from: "#3b82f6", to: "#6366f1" },
                { label: "Upvotes Received", value: upvotes,       icon: ArrowBigUp,   from: "#8b5cf6", to: "#a855f7" },
                { label: "Resolved",         value: resolved,      icon: CheckCircle2, from: "#10b981", to: "#14b8a6" },
                { label: "Resolve Rate",     value: `${resolveRate}%`, icon: TrendingUp, from: "#f59e0b", to: "#f97316" },
              ].map(({ label, value, icon: Icon, from, to }) => (
                <div key={label}
                  className="bg-slate-900/90 border border-slate-800/80 rounded-2xl p-5 backdrop-blur-sm"
                  style={{ boxShadow: "0 4px 24px rgba(0,0,0,0.3)" }}
                >
                  <div className="flex items-center justify-between mb-3">
                    <p className="text-xs text-slate-500 font-medium">{label}</p>
                    <div className="w-7 h-7 rounded-lg flex items-center justify-center"
                      style={{ background: `${from}22`, border: `1px solid ${from}33` }}>
                      <Icon size={13} style={{ color: from }} />
                    </div>
                  </div>
                  <p className="text-3xl font-bold text-white tracking-tight">
                    {loading ? <Skeleton className="w-12 h-8" /> : value}
                  </p>
                </div>
              ))}
            </div>

            {/* Status breakdown + Departments */}
            <div className="grid md:grid-cols-2 gap-4">

              {/* Status bars */}
              <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl p-6">
                <h2 className="text-sm font-semibold text-slate-300 mb-5">Status Breakdown</h2>
                {loading ? (
                  <div className="space-y-4">{[1,2,3].map(i => <Skeleton key={i} className="w-full h-8" />)}</div>
                ) : total === 0 ? (
                  <p className="text-sm text-slate-600 text-center py-6">No issues yet.</p>
                ) : (
                  <div className="space-y-4">
                    {[
                      { label: "Pending",     count: pending,  key: "Pending"      },
                      { label: "In Progress", count: inProg,   key: "In Progress"  },
                      { label: "Resolved",    count: resolved, key: "Resolved"     },
                    ].map(({ label, count, key }) => {
                      const pct = total > 0 ? (count / total) * 100 : 0;
                      const s   = STATUS_BAR[key];
                      return (
                        <div key={key}>
                          <div className="flex justify-between mb-1.5">
                            <span className={`text-xs font-medium ${s.text}`}>{label}</span>
                            <span className="text-xs text-slate-500">{count} / {total}</span>
                          </div>
                          <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
                            <div className={`h-full rounded-full ${s.bar}`} style={{ width: `${pct}%`, transition: "width 0.7s ease" }} />
                          </div>
                        </div>
                      );
                    })}
                    <div className={`flex items-center justify-between px-3 py-2.5 rounded-xl border text-xs font-medium mt-2 ${STATUS_BAR.Resolved.badge} ${STATUS_BAR.Resolved.text}`}>
                      <span>Resolution rate</span>
                      <span className="text-base font-bold">{resolveRate}%</span>
                    </div>
                  </div>
                )}
              </div>

              {/* Departments */}
              <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl p-6">
                <h2 className="text-sm font-semibold text-slate-300 mb-5">Top Departments</h2>
                {loading ? (
                  <div className="space-y-3">{[1,2,3].map(i => <Skeleton key={i} className="w-full h-10" />)}</div>
                ) : topDepts.length === 0 ? (
                  <p className="text-sm text-slate-600 text-center py-6">No data yet.</p>
                ) : (
                  <div className="space-y-2.5">
                    {topDepts.map(([dept, count], idx) => (
                      <div key={dept} className="flex items-center gap-3 px-3 py-3 rounded-xl bg-slate-800/50 border border-slate-700/40">
                        <span className="text-xs font-bold text-slate-600 w-4">#{idx + 1}</span>
                        <span className="text-sm text-slate-300 flex-1 truncate">{dept}</span>
                        <span className="text-xs font-semibold text-slate-400 bg-slate-700/60 px-2 py-0.5 rounded-full">{count}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Recent posts */}
            <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl p-6">
              <div className="flex items-center justify-between mb-5">
                <h2 className="text-sm font-semibold text-slate-300">Recent Posts</h2>
                <Link to="/myposts" className="flex items-center gap-1 text-xs text-blue-400 hover:text-blue-300 transition">
                  View all <ChevronRight size={13} />
                </Link>
              </div>

              {loading ? (
                <div className="space-y-3">{[1,2,3].map(i => <Skeleton key={i} className="w-full h-16" />)}</div>
              ) : recentIssues.length === 0 ? (
                <div className="flex flex-col items-center py-8 text-center">
                  <AlertCircle size={22} className="text-slate-700 mb-2" />
                  <p className="text-sm text-slate-500 mb-3">You haven't reported any issues yet.</p>
                  <Link to="/create-issue" className="text-xs text-blue-400 hover:text-blue-300 transition">
                    Report your first issue →
                  </Link>
                </div>
              ) : (
                <div className="space-y-2.5">
                  {recentIssues.map(issue => (
                    <div key={issue.id} className="flex items-start gap-4 px-4 py-3.5 rounded-xl bg-slate-800/40 border border-slate-700/30 hover:border-slate-600/50 transition-all duration-150">
                      <div className={`w-2 h-2 rounded-full mt-1.5 flex-shrink-0 ${URGENCY_DOT[issue.urgency] ?? "bg-slate-500"}`} />
                      <div className="flex-1 min-w-0">
                        <p className="text-sm text-slate-200 leading-snug line-clamp-1 mb-1">{issue.description}</p>
                        <div className="flex items-center gap-3 flex-wrap">
                          {issue.location?.label && (
                            <span className="flex items-center gap-1 text-xs text-slate-500">
                              <MapPin size={10} />{issue.location.label}
                            </span>
                          )}
                          <span className="flex items-center gap-1 text-xs text-slate-500">
                            <Clock3 size={10} />
                            {issue.created_at ? formatDistanceToNow(parseISO(issue.created_at), { addSuffix: true }) : "—"}
                          </span>
                          <span className="flex items-center gap-1 text-xs text-slate-500">
                            <ArrowBigUp size={11} />{issue.upvotes ?? 0}
                          </span>
                        </div>
                      </div>
                      <span className={`flex-shrink-0 text-xs px-2.5 py-1 rounded-full border font-medium ${STATUS_BAR[issue.status]?.badge ?? ""} ${STATUS_BAR[issue.status]?.text ?? "text-slate-400"}`}>
                        {issue.status}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Account info */}
            <div className="bg-slate-900/80 border border-slate-800/80 rounded-2xl p-6">
              <h2 className="text-sm font-semibold text-slate-300 mb-4">Account Details</h2>
              <div className="grid sm:grid-cols-2 gap-3">
                {[
                  { icon: ShieldCheck,  label: "Username",    value: name },
                  { icon: ShieldCheck,  label: "Role",        value: role ?? "citizen" },
                  { icon: FileText,     label: "Total Posts", value: String(total) },
                  { icon: CheckCircle2, label: "Resolved",    value: `${resolved} (${resolveRate}%)` },
                ].map(({ icon: Icon, label, value }) => (
                  <div key={label} className="flex items-center gap-3 px-4 py-3 rounded-xl bg-slate-800/50 border border-slate-700/30">
                    <Icon size={14} className="text-slate-500 flex-shrink-0" />
                    <div className="min-w-0">
                      <p className="text-[10px] text-slate-600 uppercase tracking-wider font-semibold mb-0.5">{label}</p>
                      <p className="text-sm text-slate-200 font-medium capitalize truncate">
                        {loading ? <Skeleton className="w-24 h-4" /> : value}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Danger zone */}
            <div className="bg-rose-950/20 border border-rose-900/30 rounded-2xl p-5 flex items-center justify-between gap-4">
              <div>
                <p className="text-sm font-semibold text-rose-300 mb-0.5">Sign out of CivicPulse</p>
                <p className="text-xs text-rose-400/50">You'll need to log in again to report or track issues.</p>
              </div>
              <button
                onClick={handleLogout}
                className="flex-shrink-0 flex items-center gap-2 px-5 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-sm font-semibold transition-all duration-150"
              >
                <LogOut size={14} /> Sign out
              </button>
            </div>

          </div>
        </main>
      </div>
    </AppBackground>
  );
}