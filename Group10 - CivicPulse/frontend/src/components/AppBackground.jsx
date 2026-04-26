export default function AppBackground({ children }) {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 relative">

      {/* Glow Background */}
      <div className="absolute inset-0 pointer-events-none overflow-hidden">
        <div className="absolute top-[-15%] left-[-10%] w-[600px] h-[600px] bg-blue-500/25 rounded-full blur-[160px] animate-breathe" />
        <div className="absolute bottom-[-15%] right-[-10%] w-[600px] h-[600px] bg-purple-500/25 rounded-full blur-[160px] animate-breathe" />
        <div className="absolute top-[40%] left-[50%] w-[400px] h-[400px] bg-indigo-500/10 rounded-full blur-[120px] animate-breathe" />
      </div>

      <div className="relative z-10">
        {children}
      </div>

    </div>
  );
}
