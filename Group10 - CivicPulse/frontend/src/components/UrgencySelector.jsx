// components/UrgencySelector.jsx
// Controlled urgency pill grid. Zero internal state.

const LEVELS = ["Low", "Medium", "High", "Critical"];

const STYLES = {
  Low:      { idle: "border-slate-600   text-slate-300  bg-slate-800/60  hover:border-slate-500",
              active: "border-slate-400 bg-slate-700    text-white" },
  Medium:   { idle: "border-yellow-700 text-yellow-400 bg-yellow-500/10 hover:border-yellow-500",
              active: "border-yellow-400 bg-yellow-500/20 text-yellow-300" },
  High:     { idle: "border-orange-700 text-orange-400 bg-orange-500/10 hover:border-orange-500",
              active: "border-orange-400 bg-orange-500/20 text-orange-300" },
  Critical: { idle: "border-rose-700   text-rose-400   bg-rose-500/10   hover:border-rose-500",
              active: "border-rose-400  bg-rose-500/20  text-rose-300" },
};

/**
 * Props:
 *   value    — "Low" | "Medium" | "High" | "Critical"
 *   onChange — (level: string) => void
 */
export default function UrgencySelector({ value, onChange }) {
  return (
    <div className="grid grid-cols-4 gap-2">
      {LEVELS.map((level) => {
        const s = STYLES[level];
        return (
          <button
            key={level}
            type="button"
            onClick={() => onChange(level)}
            className={`
              py-2 rounded-xl text-xs font-semibold border
              transition-all duration-150
              ${value === level ? s.active : s.idle}
            `}
          >
            {level}
          </button>
        );
      })}
    </div>
  );
}