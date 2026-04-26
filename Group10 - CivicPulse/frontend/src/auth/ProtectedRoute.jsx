import { Navigate } from "react-router-dom";
import { jwtDecode } from "jwt-decode";

export default function ProtectedRoute({ children, requiredRole }) {
  const token = localStorage.getItem("access_token");

  // If no token → redirect to login
  if (!token) {
    return <Navigate to="/login" replace />;
  }

  // If token exists
  try {
    const decoded = jwtDecode(token);
    const current_time = Date.now()/1000;

    if(decoded.exp < current_time) {
        localStorage.removeItem("access_token");
        return <Navigate to="/login?expired=true" replace />;
    }

    if(requiredRole && decoded.role !== requiredRole) {
        return <Navigate to="/unauthorized" replace />;
    }

    return children;
    
  } catch (error) {
    return <Navigate to="/login" replace />;
  }
}
