export default function Card({ children, className = "" }) {
  return (
    <div
      className={`bg-slate-900/60 backdrop-blur-xl border border-slate-800 
      rounded-2xl shadow-2xl p-8 transition-all duration-300 ${className}`}
    >
      {children}
    </div>
  );
}
