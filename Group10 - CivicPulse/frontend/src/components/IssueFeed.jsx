// Shared feed component used by CitizenFeedPage and AdminDashboardPage.
// Props control what's shown — no role logic lives inside here.
//
// Props:
//   currentUsername  string   — JWT sub, passed to IssueCard for upvote dedup
//   isEditable       bool     — if true, IssueCards show status dropdown
//   showReportBtn    bool     — if true, shows the "Report Issue" CTA
//   extraHeader      node     — optional slot rendered above the search bar
//                               (used by AdminDashboardPage for stats strip)

import { useState, useEffect, useMemo, useRef, useCallback } from "react";
import IssueCard      from "./IssueCard";
import FilterPanel    from "./FilterPanel";
import GradientButton from "./GradientButton";
import { Search, SlidersHorizontal, Plus, X, RefreshCw } from "lucide-react";
import { getIssues, updateIssueStatus } from "../services/issueService";

export default function IssueFeed({
  role,
  currentUsername,
  isEditable    = false,
  showReportBtn = false,
  extraHeader   = null,
}) {
  const [issues,      setIssues]      = useState([]);
  const [loading,     setLoading]     = useState(true);
  const [error,       setError]       = useState(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [showFilters, setShowFilters] = useState(false);
  const [filters,     setFilters]     = useState({
    sortBy: "Most Recent", status: [], urgency: [], department: [],
  });

  const filterRef = useRef(null);

  const buildParams = useCallback(() => {
    const p = {};
    if (filters.status.length     === 1) p.status_filter = filters.status[0];
    if (filters.urgency.length    === 1) p.urgency       = filters.urgency[0];
    if (filters.department.length === 1) p.department    = filters.department[0];
    p.sort_by = {
      "Most Recent":  "newest",
      "Most Upvoted": "most_upvoted",
      "Oldest":       "oldest",
    }[filters.sortBy] ?? "newest";
    return p;
  }, [filters]);

  const fetchIssues = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const { data } = await getIssues(buildParams());
      setIssues(data.issues ?? []);
    } catch {
      setError("Could not load issues. Please check your connection and try again.");
    } finally {
      setLoading(false);
    }
  }, [buildParams]);

  useEffect(() => { fetchIssues(); }, [fetchIssues]);

  const handleStatusChange = async (id, newStatus) => {
    setIssues(prev => prev.map(i => i.id === id ? { ...i, status: newStatus } : i));
    try {
      await updateIssueStatus(id, newStatus);
    } catch {
      fetchIssues(); // revert on error
    }
  };

  const filteredIssues = useMemo(() => {
    if (!searchQuery.trim()) return issues;
    const q = searchQuery.toLowerCase();
    return issues.filter(i =>
      i.description?.toLowerCase().includes(q) ||
      i.username?.toLowerCase().includes(q)     ||
      i.location?.label?.toLowerCase().includes(q)
    );
  }, [issues, searchQuery]);

  const activeFilterCount =
    filters.status.length + filters.urgency.length + filters.department.length;

  return (
    <div className="flex flex-col flex-1 min-w-0 overflow-hidden">

      {/* ── Sticky header ───────────────────────────────────────────── */}
      <header className="flex-shrink-0 bg-slate-950/70 backdrop-blur-xl border-b border-slate-800/60 z-20">

        {/* Optional extra header slot (admin stats strip) */}
        {extraHeader}

        <div className="px-6 py-4">
          <div className="flex items-center gap-3">

            <div className="relative flex-1 min-w-0">
              <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none" />
              <input
                type="text"
                placeholder="Search by issue, reporter, or location…"
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                className="w-full bg-slate-900/80 border border-slate-800 rounded-xl py-2.5 pl-9 pr-9 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-blue-500/60 transition-colors"
              />
              {searchQuery && (
                <button onClick={() => setSearchQuery("")} className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-white transition">
                  <X size={13} />
                </button>
              )}
            </div>

            <div className="relative" ref={filterRef}>
              <button
                onClick={() => setShowFilters(v => !v)}
                className={`relative flex items-center gap-2 px-3 py-2.5 rounded-xl text-sm font-medium border transition-all duration-150 ${showFilters ? "bg-slate-800 border-slate-600 text-white" : "bg-slate-900/80 border-slate-800 text-slate-400 hover:text-white hover:border-slate-700"}`}
              >
                <SlidersHorizontal size={15} />
                <span className="hidden sm:inline">Filters</span>
                {activeFilterCount > 0 && (
                  <span className="absolute -top-1.5 -right-1.5 w-4 h-4 rounded-full bg-blue-500 text-[10px] font-bold text-white flex items-center justify-center">
                    {activeFilterCount}
                  </span>
                )}
              </button>
              {showFilters && (
                <div className="absolute right-0 mt-2 z-50 animate-slideDown">
                  <FilterPanel
                    role={role}
                    filters={filters}
                    setFilters={setFilters}
                    onApply={() => setShowFilters(false)}
                    onClear={() => { setFilters({ sortBy: "Most Recent", status: [], urgency: [], department: [] }); setShowFilters(false); }}
                  />
                </div>
              )}
            </div>

            <button
              onClick={fetchIssues}
              disabled={loading}
              title="Refresh"
              className="p-2.5 rounded-xl border border-slate-800 bg-slate-900/80 text-slate-400 hover:text-white hover:border-slate-700 disabled:opacity-40 transition-all duration-150"
            >
              <RefreshCw size={15} className={loading ? "animate-spin" : ""} />
            </button>

            {showReportBtn && (
              <GradientButton to="/create-issue" size="sm">
                <Plus size={14} />
                <span className="hidden sm:inline">Report Issue</span>
              </GradientButton>
            )}
          </div>
        </div>
      </header>

      {/* ── Scrollable feed ─────────────────────────────────────────── */}
      <main className="flex-1 overflow-y-auto px-6 py-5">

        {!loading && !error && (
          <p className="text-xs text-slate-500 mb-4">
            Showing <span className="text-slate-300 font-medium">{filteredIssues.length}</span>{" "}
            {filteredIssues.length === 1 ? "issue" : "issues"}
            {searchQuery && <> for "<span className="text-blue-400">{searchQuery}</span>"</>}
          </p>
        )}

        {loading && (
          <div className="space-y-4">
            {[1,2,3].map(i => (
              <div key={i} className="h-36 rounded-2xl bg-slate-800/40 animate-pulse" style={{ animationDelay: `${i * 100}ms` }} />
            ))}
          </div>
        )}

        {!loading && error && (
          <div className="flex flex-col items-center justify-center py-20 text-center">
            <div className="w-14 h-14 rounded-2xl bg-rose-500/10 border border-rose-500/20 flex items-center justify-center mb-4">
              <RefreshCw size={22} className="text-rose-400" />
            </div>
            <p className="text-slate-300 font-medium mb-1">{error}</p>
            <button onClick={fetchIssues} className="mt-2 text-sm text-blue-400 hover:text-blue-300 transition">Try again</button>
          </div>
        )}

        {!loading && !error && filteredIssues.length === 0 && (
          <div className="flex flex-col items-center justify-center py-20 text-center">
            <div className="w-14 h-14 rounded-2xl bg-slate-800/60 flex items-center justify-center mb-4">
              <Search size={22} className="text-slate-600" />
            </div>
            <p className="text-slate-400 font-medium">No issues found</p>
            <p className="text-slate-600 text-sm mt-1">Try adjusting your filters or search query.</p>
          </div>
        )}

        {!loading && !error && filteredIssues.length > 0 && (
          <div className="space-y-3">
            {filteredIssues.map((issue, idx) => (
              <div key={issue.id} className="animate-fadeIn" style={{ animationDelay: `${idx * 40}ms` }}>
                <IssueCard
                  issue={issue}
                  currentUsername={currentUsername}
                  isEditable={isEditable}
                  onStatusChange={handleStatusChange}
                />
              </div>
            ))}
          </div>
        )}

        <div className="h-8" />
      </main>
    </div>
  );
}