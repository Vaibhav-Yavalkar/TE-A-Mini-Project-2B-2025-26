import { useState } from "react";
import { createPortal } from "react-dom";
import {
  ArrowBigUp, MapPin as MapPinIcon, Clock as ClockIcon,
  Rss, Maximize2, X, Trash2, ExternalLink,
} from "lucide-react";
import { formatDistanceToNow, parseISO } from "date-fns";
import { upvoteIssue } from "../services/issueService";


const API_BASE = "http://127.0.0.1:8000";

const STATUS_STYLES = {
  Pending:         "bg-orange-500/15 text-orange-400 border-orange-500/30",
  "In Progress":   "bg-blue-500/15   text-blue-400   border-blue-500/30",
  Resolved:        "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
};
const URGENCY_STYLES = {
  Low:      "bg-slate-700/60  text-slate-300",
  Medium:   "bg-yellow-500/15 text-yellow-400",
  High:     "bg-orange-500/15 text-orange-400",
  Critical: "bg-rose-500/20   text-rose-400",
};
const SOURCE_META = {
  twitter:  { label: "Twitter / X", color: "text-sky-400    border-sky-500/30    bg-sky-500/10" },
  facebook: { label: "Facebook",    color: "text-blue-400   border-blue-500/30   bg-blue-500/10" },
  reddit:   { label: "Reddit",      color: "text-orange-400 border-orange-500/30 bg-orange-500/10" },
};
const AVATAR_GRADIENTS = [
  ["#3b82f6","#6366f1"], ["#8b5cf6","#a855f7"],
  ["#10b981","#14b8a6"], ["#f43f5e","#ec4899"],
  ["#f59e0b","#f97316"], ["#06b6d4","#0ea5e9"],
];

function getInitialsAndGradient(name = "") {
  const initials   = name.split(" ").map((w) => w[0] ?? "").join("").toUpperCase().slice(0, 2) || "?";
  const [from, to] = AVATAR_GRADIENTS[(name.charCodeAt(0) || 0) % AVATAR_GRADIENTS.length];
  return { initials, from, to };
}

function Avatar({ name, size = 36 }) {
  const { initials, from, to } = getInitialsAndGradient(name);
  return (
    <div style={{ width: size, height: size, background: `linear-gradient(135deg, ${from}, ${to})`, borderRadius: "50%", display: "flex", alignItems: "center", justifyContent: "center", fontSize: size * 0.36, fontWeight: 700, color: "#fff", flexShrink: 0 }} aria-label={`Avatar for ${name}`}>
      {initials}
    </div>
  );
}

function formatTime(value) {
  if (!value) return "";
  try {
    const raw  = typeof value === "object" ? (value.$date ?? value) : value;
    const date = typeof raw === "string" ? parseISO(raw) : new Date(raw);
    if (isNaN(date.getTime())) return String(value);
    return formatDistanceToNow(date, { addSuffix: true });
  } catch { return String(value); }
}

function resolveImageUrl(url) {
  if (!url) return null;
  return url.startsWith("http") ? url : `${API_BASE}${url}`;
}

function ImageModal({ src, onClose }) {
  return createPortal(
    <div className="fixed inset-0 z-[999] flex items-center justify-center p-6" style={{ background: "rgba(0,0,0,0.85)", backdropFilter: "blur(6px)" }} onClick={onClose}>
      <button onClick={onClose} className="absolute top-5 right-5 p-2 rounded-xl bg-slate-800/80 border border-slate-700 text-slate-300 hover:text-white hover:bg-slate-700 transition-all duration-150" aria-label="Close">
        <X size={18} />
      </button>
      <img src={src} alt="Full size" onClick={(e) => e.stopPropagation()} className="max-w-full max-h-[90vh] rounded-2xl shadow-2xl border border-slate-700/60 object-contain" style={{ animation: "modalPop 0.18s cubic-bezier(0.16,1,0.3,1) both" }} />
      <style>{`@keyframes modalPop { from{opacity:0;transform:scale(.95)} to{opacity:1;transform:scale(1)} }`}</style>
    </div>,
    document.body
  );
}

/**
 * Props:
 *   issue           — issue document from API
 *   currentUsername — JWT sub of logged-in user
 *   isEditable      — shows status dropdown (authority/admin)
 *   onStatusChange  — (id, newStatus) => void
 *   onDelete        — () => void   when provided, shows a Delete button
 *                     the actual confirmation modal is in the parent (MyPostsPage)
 */
export default function IssueCard({ issue, currentUsername, isEditable = false, onStatusChange, onDelete }) {
  const storageKey  = `liked_${issue.id}_${currentUsername}`;
  const [upvotes,      setUpvotes]      = useState(issue.upvotes ?? 0);
  const [liked,        setLiked]        = useState(localStorage.getItem(storageKey) === "true");
  const [lightboxOpen, setLightboxOpen] = useState(false);

  const handleUpvote = async () => {
    const newLiked = !liked;
    const next     = newLiked ? upvotes + 1 : upvotes - 1;
    setLiked(newLiked);
    setUpvotes(next);
    localStorage.setItem(storageKey, String(newLiked));
    try {
      const { data } = await upvoteIssue(issue.id);
      if (data.upvoted !== newLiked) {
        setLiked(data.upvoted);
        localStorage.setItem(storageKey, String(data.upvoted));
      }
    } catch {
      setLiked(liked); setUpvotes(upvotes);
      localStorage.setItem(storageKey, String(liked));
    }
  };

  const scrapedSource = SOURCE_META[issue.source];
  const imageUrl      = resolveImageUrl(issue.image_url);

  return (
    <>
      <article className="group bg-slate-900/60 border border-slate-800/80 rounded-2xl p-5 shadow-lg hover:border-slate-700/80 hover:bg-slate-900/80 transition-all duration-200">

        {/* Header */}
        <div className="flex items-start justify-between gap-4 mb-4">
          <div className="flex items-center gap-3 min-w-0">
            <Avatar name={issue.username} size={36} />
            <div className="min-w-0">
              <p className="text-sm font-semibold text-white leading-tight truncate">{issue.username}</p>
              <div className="flex items-center gap-2 mt-0.5 flex-wrap">
                <span className="flex items-center gap-1 text-xs text-slate-500">
                  <ClockIcon size={11} />{formatTime(issue.created_at)}
                </span>
                {issue.location?.label && (
                  <span className="flex items-center gap-1 text-xs text-slate-500">
                    <span className="text-slate-700">·</span>
                    <MapPinIcon size={11} className="text-blue-500/70" />
                    <span className="text-slate-400">{issue.location.label}</span>
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Right side: status control + optional delete */}
          <div className="flex items-center gap-2 flex-shrink-0">
            {onDelete && (
              <button
                onClick={onDelete}
                className="p-1.5 rounded-lg text-slate-600 hover:text-rose-400 hover:bg-rose-500/10 border border-transparent hover:border-rose-500/20 transition-all duration-150"
                aria-label="Delete post"
                title="Delete post"
              >
                <Trash2 size={14} />
              </button>
            )}

            {isEditable ? (
              <select value={issue.status} onChange={(e) => onStatusChange?.(issue.id, e.target.value)} className="bg-slate-800 text-xs px-3 py-1.5 rounded-lg border border-slate-700 text-slate-200 focus:outline-none focus:ring-1 focus:ring-blue-500 cursor-pointer">
                <option>Pending</option>
                <option>In Progress</option>
                <option>Resolved</option>
              </select>
            ) : (
              <span className={`px-3 py-1 text-xs font-medium rounded-full border ${STATUS_STYLES[issue.status] ?? STATUS_STYLES.Pending}`}>
                {issue.status}
              </span>
            )}
          </div>
        </div>

        {/* Content */}
        {imageUrl ? (
          <div className="grid md:grid-cols-5 gap-3 mb-4 items-start">
            <div className="md:col-span-2 relative group/img">
              <img src={imageUrl} alt="Issue photo" className="w-full aspect-video rounded-xl object-cover border border-slate-800/60" onError={(e) => { e.target.closest(".group\\/img").style.display = "none"; }} />
              <button onClick={() => setLightboxOpen(true)} className="absolute top-2 right-2 p-1.5 rounded-lg bg-black/50 border border-white/10 text-white/70 hover:text-white hover:bg-black/70 opacity-0 group-hover/img:opacity-100 transition-all duration-150" aria-label="View full image">
                <Maximize2 size={13} />
              </button>
            </div>
            <p className="md:col-span-3 text-sm text-slate-300 leading-relaxed">{issue.description}</p>
          </div>
        ) : (
          <p className="text-sm text-slate-300 leading-relaxed mb-4">{issue.description}</p>
        )}

        {/* AI Classification box — only shown when ml_predictions stored on issue */}
        {issue?.ml_predictions?.department && (
          <div className="mb-3 px-3 py-2.5 rounded-xl border border-indigo-500/20 bg-indigo-500/5 flex items-center gap-2 flex-wrap">
            <span className="text-[10px] font-bold text-indigo-400 uppercase tracking-widest">AI</span>
            <span className="text-xs text-slate-200 bg-slate-800 px-2.5 py-1 rounded-lg border border-slate-700">
              {issue.ml_predictions.department}
            </span>
            {issue.ml_predictions.urgency && (
              <span className={`text-xs px-2.5 py-1 rounded-lg ${URGENCY_STYLES[issue.ml_predictions.urgency] ?? URGENCY_STYLES.Low}`}>
                {issue.ml_predictions.urgency}
              </span>
            )}
            <span className="text-xs text-indigo-400 bg-indigo-500/10 border border-indigo-500/20 px-2.5 py-1 rounded-lg">
              {issue.ml_predictions.used_image ? "CNN + NLP" : "NLP"}
            </span>
          </div>
        )}

        {/* Footer */}
        <div className="flex items-center justify-between pt-3 border-t border-slate-800/60">
          <div className="flex items-center gap-2">
            <button onClick={handleUpvote} className={`flex items-center gap-1.5 text-xs font-medium px-2.5 py-1.5 rounded-lg transition-all duration-150 ${liked ? "bg-blue-500/15 text-blue-400 border border-blue-500/30" : "text-slate-400 hover:text-white hover:bg-slate-800 border border-transparent"}`} aria-label="Upvote issue">
              <ArrowBigUp size={15} className={liked ? "fill-blue-400" : ""} />
              {upvotes}
            </button>
            {issue.department && (
              <span className="text-xs text-slate-500 bg-slate-800/70 border border-slate-700/60 px-2.5 py-1.5 rounded-lg">
                {issue.department}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            {scrapedSource && (
              issue.source_metadata?.original_url ? (
                <a
                  href={issue.source_metadata.original_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className={`flex items-center gap-1 text-xs px-2.5 py-1.5 rounded-lg border hover:opacity-80 transition ${scrapedSource.color}`}
                  title="View original post"
                >
                  <Rss size={11} />
                  {scrapedSource.label}
                  <ExternalLink size={10} className="ml-0.5 opacity-60" />
                </a>
              ) : (
                <span className={`flex items-center gap-1 text-xs px-2.5 py-1.5 rounded-lg border ${scrapedSource.color}`}>
                  <Rss size={11} />{scrapedSource.label}
                </span>
              )
            )}
            <span className={`text-xs font-medium px-2.5 py-1.5 rounded-lg ${URGENCY_STYLES[issue.urgency] ?? URGENCY_STYLES.Low}`}>
              {issue.urgency}
            </span>
          </div>
        </div>
      </article>

      {lightboxOpen && <ImageModal src={imageUrl} onClose={() => setLightboxOpen(false)} />}
    </>
  );
}