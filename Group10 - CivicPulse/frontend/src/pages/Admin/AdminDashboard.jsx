import { useState, useEffect } from "react";
import AppBackground  from "../../components/AppBackground";
import Navbar         from "../../components/Navbar";
import IssueFeed      from "../../components/IssueFeed";
import { useAuth }    from "../../hooks/useAuth";
import { getIssues }  from "../../services/issueService";
import {
  AlertCircle, Clock, CheckCircle2, Loader,
} from "lucide-react";

// ── Platform-wide stats strip shown in the sticky header ─────────────────────
function StatsStrip({ stats, loading }) {
  const items = [
    { label: "Total",       value: stats.total,      icon: AlertCircle,  color: "text-slate-300"  },
    { label: "Pending",     value: stats.pending,    icon: Clock,        color: "text-orange-400" },
    { label: "In Progress", value: stats.inProgress, icon: Loader,       color: "text-blue-400"   },
    { label: "Resolved",    value: stats.resolved,   icon: CheckCircle2, color: "text-emerald-400"},
  ];

  return (
    <div className="flex items-center gap-1 px-6 py-2.5 border-b border-slate-800/40 overflow-x-auto">
      {/* Admin label */}
      <span className="text-[10px] font-bold uppercase tracking-widest text-slate-600 mr-3 flex-shrink-0">
        All Issues
      </span>

      <div className="flex items-center gap-4 flex-shrink-0">
        {items.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="flex items-center gap-1.5">
            <Icon size={12} className={color} />
            <span className={`text-xs font-semibold ${color}`}>
              {loading ? "—" : value}
            </span>
            <span className="text-xs text-slate-600">{label}</span>
          </div>
        ))}
      </div>

      {/* Separator */}
      <div className="w-px h-4 bg-slate-800 mx-2 flex-shrink-0" />

      {/* Reddit ingestion trigger */}
      <RedditTrigger />
    </div>
  );
}

// ── Reddit manual trigger button ──────────────────────────────────────────────
function RedditTrigger() {
  const [state, setState] = useState("idle"); // idle | running | done | error

  const trigger = async () => {
    setState("running");
    try {
      const res = await fetch("http://127.0.0.1:8000/ingest/reddit", {
        method:  "POST",
        headers: { Authorization: `Bearer ${localStorage.getItem("access_token")}` },
      });
      setState(res.ok ? "done" : "error");
    } catch {
      setState("error");
    }
    setTimeout(() => setState("idle"), 3000);
  };

  return (
    <button
      onClick={trigger}
      disabled={state === "running"}
      className={`
        flex items-center gap-1.5 text-[11px] font-medium px-2.5 py-1 rounded-lg border
        transition-all duration-150 flex-shrink-0
        ${state === "done"    ? "border-emerald-600/40 text-emerald-400 bg-emerald-500/10"
        : state === "error"   ? "border-rose-600/40    text-rose-400    bg-rose-500/10"
        : state === "running" ? "border-slate-700      text-slate-500   opacity-60 cursor-not-allowed"
        :                       "border-slate-700      text-slate-400   hover:text-white hover:border-slate-600"}
      `}
    >
      {state === "running" ? "Fetching…"
        : state === "done"  ? "✓ Done"
        : state === "error" ? "Failed"
        : "↓ Fetch Reddit"}
    </button>
  );
}

// ── Page ──────────────────────────────────────────────────────────────────────
export default function AdminDashboardPage() {
  const { user, role } = useAuth();

  const [stats,        setStats]        = useState({ total: 0, pending: 0, inProgress: 0, resolved: 0 });
  const [statsLoading, setStatsLoading] = useState(true);

  // Fetch a large batch once to compute platform-wide stats
  useEffect(() => {
    getIssues({ limit: 200, sort_by: "newest" })
      .then(({ data }) => {
        const all = data.issues ?? [];
        setStats({
          total:      data.total ?? all.length,
          pending:    all.filter(i => i.status === "Pending").length,
          inProgress: all.filter(i => i.status === "In Progress").length,
          resolved:   all.filter(i => i.status === "Resolved").length,
        });
      })
      .catch(() => {})
      .finally(() => setStatsLoading(false));
  }, []);

  return (
    <AppBackground>
      <div className="flex h-screen overflow-hidden text-white font-sans">
        <Navbar role={role} user={user} />
        <IssueFeed
          role={role}
          currentUsername={user?.username}
          isEditable={true}       // all cards show status dropdown
          showReportBtn={false}   // admins don't report issues
          extraHeader={
            <StatsStrip stats={stats} loading={statsLoading} />
          }
        />
      </div>
    </AppBackground>
  );
}