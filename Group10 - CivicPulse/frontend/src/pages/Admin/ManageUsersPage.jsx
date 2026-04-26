// pages/Admin/ManageUsersPage.jsx
import { useState, useEffect, useCallback } from "react";
import AppBackground  from "../../components/AppBackground";
import Navbar         from "../../components/Navbar";
import GradientButton from "../../components/GradientButton";
import { useAuth }    from "../../hooks/useAuth";
import { getUsers, createUser } from "../../services/authService";
import {
  Users, ShieldCheck, User, Building2,
  Search, X, RefreshCw, Plus, Eye, EyeOff,
  CheckCircle2, AlertCircle, ChevronLeft, ChevronRight,
} from "lucide-react";
import { formatDistanceToNow, parseISO } from "date-fns";

// ── Constants ─────────────────────────────────────────────────────────────────

const DEPARTMENTS = [
  "Road & Infrastructure",
  "Electricity",
  "Water Supply",
  "Sanitation",
  "Public Safety",
  "General",
];

const ROLE_STYLE = {
  admin:     "bg-violet-500/15 text-violet-400 border-violet-500/25",
  authority: "bg-blue-500/15   text-blue-400   border-blue-500/25",
  citizen:   "bg-slate-700/60  text-slate-400  border-slate-700",
};

const ROLE_ICON = {
  admin:     ShieldCheck,
  authority: Building2,
  citizen:   User,
};

const AVATAR_GRADIENTS = [
  ["#3b82f6","#6366f1"], ["#8b5cf6","#a855f7"],
  ["#10b981","#14b8a6"], ["#f43f5e","#ec4899"],
  ["#f59e0b","#f97316"], ["#06b6d4","#0ea5e9"],
];
function avatarGradient(name = "") {
  return AVATAR_GRADIENTS[(name.charCodeAt(0) || 0) % AVATAR_GRADIENTS.length];
}
function getInitials(name = "") {
  return name.split(" ").map(w => w[0] ?? "").join("").toUpperCase().slice(0, 2) || "?";
}
function formatJoined(iso) {
  if (!iso) return "—";
  try { return formatDistanceToNow(parseISO(iso), { addSuffix: true }); }
  catch { return "—"; }
}

// ── Mini Avatar ───────────────────────────────────────────────────────────────
function Avatar({ name, size = 32 }) {
  const [from, to] = avatarGradient(name);
  return (
    <div style={{
      width: size, height: size, flexShrink: 0,
      background: `linear-gradient(135deg, ${from}, ${to})`,
      borderRadius: "50%", display: "flex", alignItems: "center",
      justifyContent: "center", fontSize: size * 0.36, fontWeight: 700, color: "#fff",
    }}>
      {getInitials(name)}
    </div>
  );
}

// ── Input field ───────────────────────────────────────────────────────────────
function Field({ label, error, children }) {
  return (
    <div>
      <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1.5">
        {label}
      </label>
      {children}
      {error && <p className="mt-1 text-xs text-rose-400">{error}</p>}
    </div>
  );
}

function Input({ error, ...props }) {
  return (
    <input
      className={`w-full bg-slate-800/60 border ${error ? "border-rose-500" : "border-slate-700"} rounded-xl px-4 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-blue-500/60 transition`}
      {...props}
    />
  );
}

// ── Create User slide-in panel ────────────────────────────────────────────────
function CreateUserPanel({ onClose, onCreated }) {
  const [form, setForm]       = useState({ username: "", email: "", password: "", role: "admin", dept: "" });
  const [errors, setErrors]   = useState({});
  const [showPwd, setShowPwd] = useState(false);
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState("");
  const [apiError, setApiError] = useState("");

  const set = (k, v) => {
    setForm(f => ({ ...f, [k]: v }));
    setErrors(e => ({ ...e, [k]: "" }));
    setApiError("");
  };

  const validate = () => {
    const e = {};
    if (!form.username.trim())         e.username = "Required";
    if (!form.email.trim())            e.email    = "Required";
    if (!form.email.includes("@"))     e.email    = "Invalid email";
    if (form.password.length < 6)      e.password = "Minimum 6 characters";
    if (form.role === "authority" && !form.dept) e.dept = "Required for authority users";
    return e;
  };

  const handleSubmit = async () => {
    const e = validate();
    if (Object.keys(e).length) { setErrors(e); return; }

    setLoading(true);
    setApiError("");
    try {
      const payload = { ...form };
      if (form.role !== "authority") delete payload.dept;
      await createUser(payload);
      setSuccess(`${form.role.charAt(0).toUpperCase() + form.role.slice(1)} account "${form.username}" created successfully.`);
      setForm({ username: "", email: "", password: "", role: "admin", dept: "" });
      onCreated(); // refresh user list
    } catch (err) {
      setApiError(err.response?.data?.detail ?? "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Panel */}
      <div
        className="fixed right-0 top-0 h-full w-full max-w-md z-50 bg-slate-950 border-l border-slate-800/80 flex flex-col shadow-2xl"
        style={{ animation: "slideInRight 0.25s cubic-bezier(0.16,1,0.3,1) both" }}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-5 border-b border-slate-800/60">
          <div>
            <h2 className="text-base font-bold text-white">Create New User</h2>
            <p className="text-xs text-slate-500 mt-0.5">Admin-controlled account creation</p>
          </div>
          <button onClick={onClose} className="p-1.5 rounded-lg text-slate-500 hover:text-white hover:bg-slate-800 transition">
            <X size={16} />
          </button>
        </div>

        {/* Form */}
        <div className="flex-1 overflow-y-auto px-6 py-6 space-y-5">

          {/* Role selector — shown first so dept field can conditionally appear */}
          <Field label="Role" error={errors.role}>
            <div className="grid grid-cols-3 gap-2">
              {["admin", "authority", "citizen"].map(r => {
                const Icon = ROLE_ICON[r];
                const active = form.role === r;
                return (
                  <button
                    key={r}
                    onClick={() => set("role", r)}
                    className={`flex flex-col items-center gap-1.5 py-3 rounded-xl border text-xs font-semibold transition-all duration-150 capitalize
                      ${active
                        ? "bg-blue-500/15 border-blue-500/40 text-blue-400"
                        : "border-slate-700 text-slate-500 hover:border-slate-600 hover:text-slate-300"
                      }`}
                  >
                    <Icon size={16} />
                    {r}
                  </button>
                );
              })}
            </div>
          </Field>

          <Field label="Username" error={errors.username}>
            <Input
              placeholder="e.g. admin_priya"
              value={form.username}
              onChange={e => set("username", e.target.value)}
              error={errors.username}
            />
          </Field>

          <Field label="Email" error={errors.email}>
            <Input
              type="email"
              placeholder="e.g. priya@civicpulse.in"
              value={form.email}
              onChange={e => set("email", e.target.value)}
              error={errors.email}
            />
          </Field>

          <Field label="Password" error={errors.password}>
            <div className="relative">
              <Input
                type={showPwd ? "text" : "password"}
                placeholder="Minimum 6 characters"
                value={form.password}
                onChange={e => set("password", e.target.value)}
                error={errors.password}
              />
              <button
                onClick={() => setShowPwd(v => !v)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300 transition"
              >
                {showPwd ? <EyeOff size={15} /> : <Eye size={15} />}
              </button>
            </div>
          </Field>

          {/* Department — only for authority */}
          {form.role === "authority" && (
            <Field label="Department" error={errors.dept}>
              <select
                value={form.dept}
                onChange={e => set("dept", e.target.value)}
                className={`w-full bg-slate-800/60 border ${errors.dept ? "border-rose-500" : "border-slate-700"} rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:ring-1 focus:ring-blue-500/60 transition`}
              >
                <option value="">Select department…</option>
                {DEPARTMENTS.map(d => <option key={d} value={d}>{d}</option>)}
              </select>
            </Field>
          )}

          {/* Contextual tip */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 text-xs text-slate-500 leading-relaxed">
            {form.role === "admin" && "Admin accounts have full access: view all issues, update statuses, manage users, trigger Reddit ingestion, and view platform analytics."}
            {form.role === "authority" && "Authority accounts see only issues routed to their assigned department and can update issue statuses."}
            {form.role === "citizen" && "Citizen accounts can report issues, upvote, and track their own posts. Use this to pre-register a citizen without them signing up."}
          </div>

          {/* Success */}
          {success && (
            <div className="flex items-start gap-3 bg-emerald-500/10 border border-emerald-500/25 rounded-xl p-4">
              <CheckCircle2 size={16} className="text-emerald-400 flex-shrink-0 mt-0.5" />
              <p className="text-sm text-emerald-400">{success}</p>
            </div>
          )}

          {/* API error */}
          {apiError && (
            <div className="flex items-start gap-3 bg-rose-500/10 border border-rose-500/25 rounded-xl p-4">
              <AlertCircle size={16} className="text-rose-400 flex-shrink-0 mt-0.5" />
              <p className="text-sm text-rose-400">{apiError}</p>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-5 border-t border-slate-800/60 flex gap-3">
          <button
            onClick={onClose}
            className="flex-1 py-2.5 rounded-xl border border-slate-700 text-sm font-medium text-slate-400 hover:text-white hover:border-slate-600 transition"
          >
            Cancel
          </button>
          <GradientButton onClick={handleSubmit} size="sm" className="flex-1 justify-center">
            {loading
              ? <><RefreshCw size={14} className="animate-spin" /> Creating…</>
              : <><Plus size={14} /> Create Account</>
            }
          </GradientButton>
        </div>
      </div>

      <style>{`
        @keyframes slideInRight {
          from { transform: translateX(100%); opacity: 0; }
          to   { transform: translateX(0);    opacity: 1; }
        }
      `}</style>
    </>
  );
}

// ── Page ──────────────────────────────────────────────────────────────────────
export default function ManageUsersPage() {
  const { user, role } = useAuth();

  const [users,        setUsers]        = useState([]);
  const [total,        setTotal]        = useState(0);
  const [loading,      setLoading]      = useState(true);
  const [error,        setError]        = useState(null);
  const [search,       setSearch]       = useState("");
  const [roleFilter,   setRoleFilter]   = useState("all");
  const [page,         setPage]         = useState(1);
  const [showPanel,    setShowPanel]    = useState(false);

  const LIMIT = 20;

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const { data } = await getUsers({ page, limit: LIMIT });
      setUsers(data.users ?? []);
      setTotal(data.total ?? 0);
    } catch {
      setError("Could not load users.");
    } finally {
      setLoading(false);
    }
  }, [page]);

  useEffect(() => { fetchUsers(); }, [fetchUsers]);

  // Client-side filter + search (all users fetched per page already)
  const filtered = users.filter(u => {
    const matchRole   = roleFilter === "all" || u.role === roleFilter;
    const matchSearch = !search.trim() ||
      u.username?.toLowerCase().includes(search.toLowerCase()) ||
      u.email?.toLowerCase().includes(search.toLowerCase());
    return matchRole && matchSearch;
  });

  const totalPages = Math.ceil(total / LIMIT);

  // Role counts from current page
  const counts = users.reduce((acc, u) => { acc[u.role] = (acc[u.role] ?? 0) + 1; return acc; }, {});

  return (
    <AppBackground>
      <div className="flex h-screen overflow-hidden text-white font-sans">
        <Navbar role={role} user={user} />

        <div className="flex flex-col flex-1 min-w-0 overflow-hidden">

          {/* ── Header ──────────────────────────────────────────────── */}
          <header className="flex-shrink-0 px-6 py-4 bg-slate-950/70 backdrop-blur-xl border-b border-slate-800/60 z-20">
            <div className="flex items-center gap-3">

              {/* Search */}
              <div className="relative flex-1 min-w-0">
                <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none" />
                <input
                  type="text"
                  placeholder="Search by username or email…"
                  value={search}
                  onChange={e => setSearch(e.target.value)}
                  className="w-full bg-slate-900/80 border border-slate-800 rounded-xl py-2.5 pl-9 pr-9 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-blue-500/60 transition"
                />
                {search && (
                  <button onClick={() => setSearch("")} className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-white transition">
                    <X size={13} />
                  </button>
                )}
              </div>

              {/* Role filter tabs */}
              <div className="flex items-center gap-1 bg-slate-900/80 border border-slate-800 rounded-xl p-1">
                {["all", "admin", "authority", "citizen"].map(r => (
                  <button
                    key={r}
                    onClick={() => setRoleFilter(r)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold capitalize transition-all duration-150
                      ${roleFilter === r
                        ? "bg-slate-700 text-white"
                        : "text-slate-500 hover:text-slate-300"
                      }`}
                  >
                    {r}
                    {r !== "all" && counts[r] ? <span className="ml-1 opacity-60">({counts[r]})</span> : null}
                  </button>
                ))}
              </div>

              {/* Refresh */}
              <button
                onClick={fetchUsers}
                disabled={loading}
                className="p-2.5 rounded-xl border border-slate-800 bg-slate-900/80 text-slate-400 hover:text-white hover:border-slate-700 disabled:opacity-40 transition-all duration-150"
              >
                <RefreshCw size={15} className={loading ? "animate-spin" : ""} />
              </button>

              {/* Create button */}
              <GradientButton onClick={() => setShowPanel(true)} size="sm">
                <Plus size={14} />
                <span className="hidden sm:inline">Create User</span>
              </GradientButton>
            </div>
          </header>

          {/* ── Content ─────────────────────────────────────────────── */}
          <main className="flex-1 overflow-y-auto px-6 py-5">

            {/* Stats strip */}
            {!loading && (
              <div className="flex items-center gap-4 mb-5 flex-wrap">
                <div className="flex items-center gap-2 text-xs text-slate-500">
                  <Users size={13} className="text-slate-600" />
                  <span className="text-slate-300 font-semibold">{total}</span> total users
                </div>
                {[
                  { r: "admin",     color: "text-violet-400", bg: "bg-violet-500/10 border-violet-500/20" },
                  { r: "authority", color: "text-blue-400",   bg: "bg-blue-500/10   border-blue-500/20"   },
                  { r: "citizen",   color: "text-slate-400",  bg: "bg-slate-700/40  border-slate-700"      },
                ].map(({ r, color, bg }) => counts[r] ? (
                  <span key={r} className={`text-xs font-semibold px-2.5 py-1 rounded-full border capitalize ${color} ${bg}`}>
                    {counts[r]} {r}{counts[r] !== 1 ? "s" : ""}
                  </span>
                ) : null)}
              </div>
            )}

            {/* Loading */}
            {loading && (
              <div className="space-y-2">
                {[1,2,3,4,5].map(i => (
                  <div key={i} className="h-16 rounded-2xl bg-slate-800/40 animate-pulse" style={{ animationDelay: `${i * 60}ms` }} />
                ))}
              </div>
            )}

            {/* Error */}
            {!loading && error && (
              <div className="flex flex-col items-center justify-center py-20 text-center">
                <AlertCircle size={22} className="text-rose-500 mb-3" />
                <p className="text-slate-400">{error}</p>
                <button onClick={fetchUsers} className="mt-3 text-sm text-blue-400 hover:text-blue-300 transition">Try again</button>
              </div>
            )}

            {/* Empty search */}
            {!loading && !error && filtered.length === 0 && (
              <div className="flex flex-col items-center justify-center py-20 text-center">
                <Users size={24} className="text-slate-700 mb-3" />
                <p className="text-slate-500 font-medium">No users match your search.</p>
              </div>
            )}

            {/* User table */}
            {!loading && !error && filtered.length > 0 && (
              <div className="bg-slate-900/60 border border-slate-800/80 rounded-2xl overflow-hidden">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-slate-800/60">
                      <th className="text-left text-[11px] font-bold text-slate-600 uppercase tracking-wider px-5 py-3">User</th>
                      <th className="text-left text-[11px] font-bold text-slate-600 uppercase tracking-wider px-5 py-3">Email</th>
                      <th className="text-left text-[11px] font-bold text-slate-600 uppercase tracking-wider px-5 py-3">Role</th>
                      <th className="text-left text-[11px] font-bold text-slate-600 uppercase tracking-wider px-5 py-3 hidden md:table-cell">Department</th>
                      <th className="text-left text-[11px] font-bold text-slate-600 uppercase tracking-wider px-5 py-3 hidden lg:table-cell">Joined</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/40">
                    {filtered.map((u, idx) => {
                      const RoleIcon = ROLE_ICON[u.role] ?? User;
                      return (
                        <tr
                          key={u.id}
                          className="hover:bg-slate-800/20 transition-colors duration-100"
                          style={{ animationDelay: `${idx * 30}ms` }}
                        >
                          {/* User */}
                          <td className="px-5 py-3.5">
                            <div className="flex items-center gap-3">
                              <Avatar name={u.username} size={32} />
                              <span className="text-sm font-semibold text-white">{u.username}</span>
                            </div>
                          </td>

                          {/* Email */}
                          <td className="px-5 py-3.5">
                            <span className="text-sm text-slate-400">{u.email ?? "—"}</span>
                          </td>

                          {/* Role */}
                          <td className="px-5 py-3.5">
                            <span className={`inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full border capitalize ${ROLE_STYLE[u.role] ?? ROLE_STYLE.citizen}`}>
                              <RoleIcon size={10} />
                              {u.role}
                            </span>
                          </td>

                          {/* Department */}
                          <td className="px-5 py-3.5 hidden md:table-cell">
                            <span className="text-sm text-slate-500">{u.dept ?? "—"}</span>
                          </td>

                          {/* Joined */}
                          <td className="px-5 py-3.5 hidden lg:table-cell">
                            <span className="text-xs text-slate-500">{formatJoined(u.created_at)}</span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between mt-5">
                <span className="text-xs text-slate-500">
                  Page {page} of {totalPages} — {total} users total
                </span>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setPage(p => Math.max(1, p - 1))}
                    disabled={page === 1}
                    className="p-2 rounded-xl border border-slate-800 text-slate-400 hover:text-white hover:border-slate-700 disabled:opacity-30 transition"
                  >
                    <ChevronLeft size={15} />
                  </button>
                  <button
                    onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                    disabled={page === totalPages}
                    className="p-2 rounded-xl border border-slate-800 text-slate-400 hover:text-white hover:border-slate-700 disabled:opacity-30 transition"
                  >
                    <ChevronRight size={15} />
                  </button>
                </div>
              </div>
            )}

            <div className="h-8" />
          </main>
        </div>
      </div>

      {/* Slide-in create panel */}
      {showPanel && (
        <CreateUserPanel
          onClose={() => setShowPanel(false)}
          onCreated={fetchUsers}
        />
      )}
    </AppBackground>
  );
}