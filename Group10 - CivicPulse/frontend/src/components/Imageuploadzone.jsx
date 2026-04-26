// Drag-and-drop / click-to-browse image picker.
// Fully controlled — zero internal state except drag-over highlight.

import { useRef, useState } from "react";
import { ImagePlus, X } from "lucide-react";

/**
 * Props:
 *   preview  — data URL string | null  (parent holds this)
 *   onFile   — (File) => void
 *   onRemove — () => void
 */
export default function ImageUploadZone({ preview, onFile, onRemove }) {
  const fileRef = useRef(null);
  const [drag, setDrag] = useState(false);

  const handle = (file) => {
    if (file?.type.startsWith("image/")) onFile(file);
  };

  if (preview) {
    return (
      <div className="relative rounded-xl overflow-hidden border border-slate-700 group">
        <img
          src={preview}
          alt="Issue preview"
          className="w-full aspect-video object-cover"
        />
        <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
          <button
            type="button"
            onClick={onRemove}
            className="flex items-center gap-1.5 text-sm text-white bg-rose-600/80 hover:bg-rose-600 px-3 py-1.5 rounded-lg transition"
          >
            <X size={14} /> Remove
          </button>
        </div>
      </div>
    );
  }

  return (
    <>
      <div
        onClick={() => fileRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); handle(e.dataTransfer.files[0]); }}
        className={`
          w-full border-2 border-dashed rounded-xl cursor-pointer
          flex flex-col items-center justify-center py-10 gap-3
          transition-all duration-200
          ${drag
            ? "border-blue-500 bg-blue-500/10"
            : "border-slate-700 bg-slate-800/30 hover:border-slate-600 hover:bg-slate-800/50"
          }
        `}
      >
        <div className="w-10 h-10 rounded-xl bg-slate-700/60 flex items-center justify-center">
          <ImagePlus size={20} className="text-slate-400" />
        </div>
        <div className="text-center">
          <p className="text-sm text-slate-300 font-medium">
            Drop image here or <span className="text-blue-400">browse</span>
          </p>
          <p className="text-xs text-slate-600 mt-0.5">PNG, JPG, WEBP · max 10 MB</p>
        </div>
      </div>

      <input
        ref={fileRef}
        type="file"
        accept="image/*"
        className="hidden"
        onChange={(e) => handle(e.target.files[0])}
      />
    </>
  );
}