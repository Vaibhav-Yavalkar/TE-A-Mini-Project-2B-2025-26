import { createPortal } from "react-dom";
import { Trash2, X, Loader2 } from "lucide-react";

/**
 * Props:
 *   onConfirm  — async () => void  called when user clicks Delete
 *   onCancel   — () => void
 *   loading    — bool  shows spinner on the confirm button while deleting
 */
export default function DeleteConfirmModal({ onConfirm, onCancel, loading }) {
  return createPortal(
    <div
      className="fixed inset-0 z-[999] flex items-center justify-center p-6"
      style={{ background: "rgba(0,0,0,0.75)", backdropFilter: "blur(4px)" }}
      onClick={onCancel}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-sm bg-slate-900 border border-slate-700/80 rounded-2xl p-6 shadow-2xl"
        style={{ animation: "modalPop 0.18s cubic-bezier(0.16,1,0.3,1) both" }}
      >
        {/* Header */}
        <div className="flex items-start justify-between mb-4">
          <div className="w-10 h-10 rounded-xl bg-rose-500/15 border border-rose-500/30 flex items-center justify-center">
            <Trash2 size={18} className="text-rose-400" />
          </div>
          <button
            onClick={onCancel}
            className="p-1.5 rounded-lg text-slate-500 hover:text-white hover:bg-slate-800 transition"
          >
            <X size={16} />
          </button>
        </div>

        <h3 className="text-base font-semibold text-white mb-1">Delete this issue?</h3>
        <p className="text-sm text-slate-400 mb-6 leading-relaxed">
          This will permanently remove the post and its image from the database. This action cannot be undone.
        </p>

        {/* Actions */}
        <div className="flex gap-3">
          <button
            onClick={onCancel}
            disabled={loading}
            className="flex-1 py-2.5 rounded-xl text-sm font-medium border border-slate-700 text-slate-300 hover:text-white hover:border-slate-600 transition disabled:opacity-40"
          >
            Cancel
          </button>
          <button
            onClick={onConfirm}
            disabled={loading}
            className="flex-1 py-2.5 rounded-xl text-sm font-medium bg-rose-600 hover:bg-rose-500 text-white transition flex items-center justify-center gap-2 disabled:opacity-60"
          >
            {loading ? <><Loader2 size={14} className="animate-spin" /> Deleting…</> : <><Trash2 size={14} /> Delete</>}
          </button>
        </div>
      </div>

      <style>{`
        @keyframes modalPop {
          from { opacity: 0; transform: scale(0.95) translateY(8px); }
          to   { opacity: 1; transform: scale(1)    translateY(0); }
        }
      `}</style>
    </div>,
    document.body
  );
}