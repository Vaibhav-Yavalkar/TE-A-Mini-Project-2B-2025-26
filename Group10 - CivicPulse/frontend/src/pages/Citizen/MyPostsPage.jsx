import { useState, useEffect, useMemo, useCallback } from "react";
import { Link } from "react-router-dom";
import Navbar            from "../../components/Navbar";
import AppBackground     from "../../components/AppBackground";
import IssueCard         from "../../components/IssueCard";
import DeleteConfirmModal from "../../components/DeleteConfirmModal";
import { Search, X, RefreshCw, Plus, FileText } from "lucide-react";
import { getMyIssues, deleteIssue } from "../../services/issueService";
import { useAuth }       from "../../hooks/useAuth";

// ── Status summary pill ───────────────────────────────────────────────────────
const STATUS_COUNTS_STYLE = {
  Pending:       "bg-orange-500/10  text-orange-400  border-orange-500/20",
  "In Progress": "bg-blue-500/10    text-blue-400    border-blue-500/20",
  Resolved:      "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
};

export default function MyPostsPage() {
  const { user, role } = useAuth();

  const [issues,      setIssues]      = useState([]);
  const [loading,     setLoading]     = useState(true);
  const [error,       setError]       = useState(null);
  const [searchQuery, setSearchQuery] = useState("");

  // Delete flow state
  const [pendingDelete, setPendingDelete] = useState(null);  // issue id to delete
  const [deleting,      setDeleting]      = useState(false);

  // ── Fetch ───────────────────────────────────────────────────────────────────
  const fetchMyIssues = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const { data } = await getMyIssues({ sort_by: "newest" });
      setIssues(data.issues ?? []);
    } catch {
      setError("Could not load your posts. Please try again.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchMyIssues(); }, [fetchMyIssues]);

  // ── Delete ──────────────────────────────────────────────────────────────────
  const handleDeleteConfirm = async () => {
    if (!pendingDelete) return;
    setDeleting(true);
    try {
      await deleteIssue(pendingDelete);
      // Remove from local state immediately — no need to re-fetch
      setIssues((prev) => prev.filter((i) => i.id !== pendingDelete));
      // Clear liked state from localStorage for this post
      localStorage.removeItem(`liked_${pendingDelete}_${user?.username}`);
    } catch {
      // Could show a toast here — for now just close and let user retry
    } finally {
      setDeleting(false);
      setPendingDelete(null);
    }
  };

  // ── Stats derived from fetched issues ──────────────────────────────────────
  const stats = useMemo(() => {
    const counts = { Pending: 0, "In Progress": 0, Resolved: 0 };
    let totalUpvotes = 0;
    issues.forEach((i) => {
      if (counts[i.status] !== undefined) counts[i.status]++;
      totalUpvotes += i.upvotes ?? 0;
    });
    return { counts, totalUpvotes };
  }, [issues]);

  // ── Client-side search ──────────────────────────────────────────────────────
  const filtered = useMemo(() => {
    if (!searchQuery.trim()) return issues;
    const q = searchQuery.toLowerCase();
    return issues.filter(
      (i) =>
        i.description?.toLowerCase().includes(q) ||
        i.location?.label?.toLowerCase().includes(q) ||
        i.department?.toLowerCase().includes(q)
    );
  }, [issues, searchQuery]);

  // ── Render ──────────────────────────────────────────────────────────────────
  return (
    <AppBackground>
      <div className="flex h-screen overflow-hidden text-white font-sans">
        <Navbar role={role} user={user} />

        <div className="flex flex-col flex-1 min-w-0 overflow-hidden">

          {/* Sticky header */}
          <header className="flex-shrink-0 px-6 py-4 bg-slate-950/70 backdrop-blur-xl border-b border-slate-800/60 z-20">
            <div className="flex items-center gap-3">
              <div className="relative flex-1 min-w-0">
                <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none" />
                <input
                  type="text"
                  placeholder="Search your posts…"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full bg-slate-900/80 border border-slate-800 rounded-xl py-2.5 pl-9 pr-9 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-blue-500/60 transition-colors"
                />
                {searchQuery && (
                  <button onClick={() => setSearchQuery("")} className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-white transition">
                    <X size={13} />
                  </button>
                )}
              </div>

              <button
                onClick={fetchMyIssues}
                disabled={loading}
                title="Refresh"
                className="p-2.5 rounded-xl border border-slate-800 bg-slate-900/80 text-slate-400 hover:text-white hover:border-slate-700 disabled:opacity-40 transition-all duration-150"
              >
                <RefreshCw size={15} className={loading ? "animate-spin" : ""} />
              </button>

              <Link
                to="/create-issue"
                className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-semibold bg-gradient-to-r from-blue-500 via-indigo-500 to-purple-600 text-white hover:opacity-90 transition"
              >
                <Plus size={14} />
                <span className="hidden sm:inline">Report Issue</span>
              </Link>
            </div>
          </header>

          {/* Scrollable content */}
          <main className="flex-1 overflow-y-auto px-6 py-5">

            {/* Stats bar — only shown when posts exist */}
            {!loading && !error && issues.length > 0 && (
              <div className="flex items-center gap-3 mb-5 flex-wrap">
                <p className="text-xs text-slate-500 mr-1">
                  <span className="text-slate-300 font-medium">{issues.length}</span> post{issues.length !== 1 ? "s" : ""}
                </p>

                {Object.entries(stats.counts).map(([s, count]) => (
                  count > 0 && (
                    <span key={s} className={`text-xs px-2.5 py-1 rounded-full border font-medium ${STATUS_COUNTS_STYLE[s]}`}>
                      {count} {s}
                    </span>
                  )
                ))}

                <span className="text-xs px-2.5 py-1 rounded-full border border-blue-500/20 bg-blue-500/10 text-blue-400 font-medium ml-auto">
                  {stats.totalUpvotes} total upvotes
                </span>
              </div>
            )}

            {/* Loading skeleton */}
            {loading && (
              <div className="space-y-4">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="h-36 rounded-2xl bg-slate-800/40 animate-pulse" style={{ animationDelay: `${i * 100}ms` }} />
                ))}
              </div>
            )}

            {/* Error */}
            {!loading && error && (
              <div className="flex flex-col items-center justify-center py-20 text-center">
                <div className="w-14 h-14 rounded-2xl bg-rose-500/10 border border-rose-500/20 flex items-center justify-center mb-4">
                  <RefreshCw size={22} className="text-rose-400" />
                </div>
                <p className="text-slate-300 font-medium mb-1">{error}</p>
                <button onClick={fetchMyIssues} className="mt-2 text-sm text-blue-400 hover:text-blue-300 transition">Try again</button>
              </div>
            )}

            {/* Empty state */}
            {!loading && !error && issues.length === 0 && (
              <div className="flex flex-col items-center justify-center py-24 text-center">
                <div className="w-16 h-16 rounded-2xl bg-slate-800/60 flex items-center justify-center mb-4">
                  <FileText size={26} className="text-slate-600" />
                </div>
                <p className="text-slate-300 font-semibold mb-1">No posts yet</p>
                <p className="text-slate-600 text-sm mb-6">Issues you report will appear here.</p>
                <Link
                  to="/create-issue"
                  className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-semibold bg-gradient-to-r from-blue-500 via-indigo-500 to-purple-600 text-white hover:opacity-90 transition"
                >
                  <Plus size={14} /> Report your first issue
                </Link>
              </div>
            )}

            {/* Search empty */}
            {!loading && !error && issues.length > 0 && filtered.length === 0 && (
              <div className="flex flex-col items-center justify-center py-20 text-center">
                <div className="w-14 h-14 rounded-2xl bg-slate-800/60 flex items-center justify-center mb-4">
                  <Search size={22} className="text-slate-600" />
                </div>
                <p className="text-slate-400 font-medium">No posts match your search</p>
              </div>
            )}

            {/* Posts — IssueCard with onDelete prop */}
            {!loading && !error && filtered.length > 0 && (
              <div className="space-y-3">
                {filtered.map((issue, idx) => (
                  <div key={issue.id} className="animate-fadeIn" style={{ animationDelay: `${idx * 40}ms` }}>
                    <IssueCard
                      issue={issue}
                      currentUsername={user?.username}
                      isEditable={false}
                      onDelete={() => setPendingDelete(issue.id)}
                    />
                  </div>
                ))}
              </div>
            )}

            <div className="h-8" />
          </main>
        </div>
      </div>

      {/* Delete confirmation modal */}
      {pendingDelete && (
        <DeleteConfirmModal
          loading={deleting}
          onConfirm={handleDeleteConfirm}
          onCancel={() => !deleting && setPendingDelete(null)}
        />
      )}
    </AppBackground>
  );
}