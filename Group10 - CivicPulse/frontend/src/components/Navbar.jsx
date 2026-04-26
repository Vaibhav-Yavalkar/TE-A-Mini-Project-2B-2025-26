import { NavLink } from "react-router-dom";
import { Home, BarChart3, FileText, Users, Menu, X } from "lucide-react";
import { useState } from "react";

const linksByRole = {
  citizen: [
    { to: "/citizen-feedpage",      label: "Home / Feed",      icon: Home },
    { to: "/analytics", label: "Analytics",         icon: BarChart3 },
    { to: "/myposts",   label: "My Posts",          icon: FileText },
    { to: "/profile",   label: "Profile",           icon: Users },
  ],
  admin: [
    { to: "/admin-dashboard",      label: "All Issues",        icon: Home },
    { to: "/analytics", label: "System Analytics",  icon: BarChart3 },
    { to: "/users",     label: "Manage Users",      icon: Users },
    { to: "/profile",   label: "Profile",           icon: Users },
  ],
  authority: [
    { to: "/feed",      label: "Dept Issues",       icon: Home },
    { to: "/analytics", label: "Dept Analytics",    icon: BarChart3 },
  ],
};

const AVATAR_GRADIENTS = [
  "from-blue-500 to-indigo-600",
  "from-violet-500 to-purple-600",
  "from-emerald-500 to-teal-600",
  "from-rose-500 to-pink-600",
  "from-amber-500 to-orange-600",
  "from-cyan-500 to-sky-600",
];

function avatarGradient(name = "") {
  return AVATAR_GRADIENTS[(name.charCodeAt(0) || 0) % AVATAR_GRADIENTS.length];
}

/**
 * Props:
 *   role — string from useAuth()
 *   user — { username, role } from useAuth()
 *          user.username is the `sub` field from the decoded JWT.
 */
export default function Navbar({ role, user }) {
  const [collapsed, setCollapsed] = useState(false);

  const links    = linksByRole[role] ?? [];
  // user.username comes from JWT sub — "Manas", "admin_user", etc.
  const name     = user?.username ?? "";
  const initials = name.split(" ").map((w) => w[0] ?? "").join("").toUpperCase().slice(0, 2) || "?";
  const gradient = avatarGradient(name);

  return (
    <aside
      style={{ transition: "width 280ms cubic-bezier(0.4,0,0.2,1)" }}
      className={`
        ${collapsed ? "w-[68px]" : "w-60"}
        flex-shrink-0 h-screen sticky top-0
        bg-slate-950/80 backdrop-blur-xl border-r border-slate-800/60
        flex flex-col justify-between overflow-hidden z-30
      `}
    >
      {/* Top */}
      <div>
        <div className="flex items-center justify-between px-4 py-5 border-b border-slate-800/60">
          <span className={`text-lg font-bold tracking-tight whitespace-nowrap bg-gradient-to-r from-blue-400 via-indigo-400 to-purple-400 bg-clip-text text-transparent transition-all duration-200 ${collapsed ? "opacity-0 w-0 overflow-hidden" : "opacity-100"}`}>
            CivicPulse
          </span>
          <button
            onClick={() => setCollapsed(!collapsed)}
            aria-label="Toggle sidebar"
            className="flex-shrink-0 p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800/60 transition-colors duration-150"
          >
            {collapsed ? <Menu size={18} /> : <X size={18} />}
          </button>
        </div>

        <nav className="mt-3 flex flex-col gap-0.5 px-2">
          {links.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              title={collapsed ? item.label : undefined}
              className={({ isActive }) => `
                flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium
                transition-all duration-150 group relative
                ${isActive ? "bg-slate-800 text-white" : "text-slate-400 hover:text-white hover:bg-slate-800/50"}
              `}
            >
              {({ isActive }) => (
                <>
                  {isActive && <span className="absolute left-0 top-1/2 -translate-y-1/2 w-0.5 h-5 bg-blue-500 rounded-full" />}
                  <item.icon size={17} className={`flex-shrink-0 ${isActive ? "text-blue-400" : ""}`} />
                  {!collapsed && <span className="whitespace-nowrap truncate">{item.label}</span>}
                </>
              )}
            </NavLink>
          ))}
        </nav>
      </div>

      {/* Bottom — user identity from JWT */}
      <div className="px-2 pb-4 border-t border-slate-800/60 pt-3">
        <div className={`flex items-center gap-3 px-2 py-2 rounded-xl ${collapsed ? "justify-center" : ""}`}>
          <div className={`w-8 h-8 rounded-full flex-shrink-0 bg-gradient-to-br ${gradient} flex items-center justify-center text-xs font-bold text-white`}>
            {initials}
          </div>
          {!collapsed && (
            <div className="min-w-0">
              {/* username from JWT sub field */}
              <p className="text-sm font-semibold text-white truncate">{name || "—"}</p>
              <p className="text-xs text-slate-500 capitalize">{user?.role ?? role}</p>
            </div>
          )}
        </div>
      </div>
    </aside>
  );
}