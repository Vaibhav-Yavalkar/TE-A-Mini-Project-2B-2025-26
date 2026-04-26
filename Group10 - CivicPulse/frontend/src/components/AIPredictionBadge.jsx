import { Cpu } from "lucide-react";

export default function AIPredictionBadge({ source = "NLP", className = "" }) {
  return (
    <span
      title={`Auto-classified by ${source} model`}
      className={`inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded text-[10px]
                 font-semibold tracking-wide border cursor-default select-none
                 bg-violet-500/10 text-violet-400 border-violet-500/25 ${className}`}
    >
      <Cpu size={9} />
      {source === "CNN" ? "AI · Image" : "AI · NLP"}
    </span>
  );
}