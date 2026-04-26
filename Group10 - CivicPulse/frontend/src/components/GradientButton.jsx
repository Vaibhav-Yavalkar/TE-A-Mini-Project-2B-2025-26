import { Link } from "react-router-dom";

export default function GradientButton({
  children,
  to,
  onClick,
  variant = "default",
  size = "md",
  fullWidth = false,
  type = "button",
  className = "",
}) {
	const baseStyle =
"		group inline-flex items-center justify-center gap-3 font-semibold rounded-xl transition-transform duration-300 ease-out hover:scale-[1.02]";

  const variants = {
    default:
      "bg-gradient-to-r from-blue-500 via-indigo-500 to-purple-600 hover:from-blue-600 hover:via-indigo-600 hover:to-purple-700 text-white transition-colors duration-300",
    blue:
      "bg-gradient-to-r from-blue-500 to-indigo-600 text-white",
    green:
      "bg-emerald-700 hover:bg-emerald-700 text-white border border-emerald-700 shadow-sm transition-colors duration-200",
    red:
      "bg-rose-700 hover:bg-rose-700 text-white border border-rose-700 shadow-sm transition-colors duration-200",
  };

  const sizes = {
    sm: "px-5 py-2 text-sm",
    md: "px-8 py-3 text-base",
    lg: "px-10 py-4 text-lg",
  };

  const width = fullWidth ? "w-full" : "";

  const finalClass = `${baseStyle} ${variants[variant]} ${sizes[size]} ${width} ${className}`;

  if (to) {
    return (
      <Link to={to} className={finalClass}>
        {children}
      </Link>
    );
  }

  return (
    <button type={type} onClick={onClick} className={finalClass}>
      {children}
    </button>
  );
}