// Decodes the JWT stored in localStorage and returns the current user.
// Returns: { username, role, dept, userId } or null if not logged in.

import { useMemo } from "react";

function decodeJWT(token) {
  try {
    // JWT structure: header.payload.signature
    // Payload is Base64URL encoded — decode it to get the claims.
    const base64 = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    const json   = atob(base64);
    return JSON.parse(json);
  } catch {
    return null;
  }
}

export function useAuth() {
  return useMemo(() => {
    const token = localStorage.getItem("access_token");
    if (!token) return { user: null, role: null };

    const payload = decodeJWT(token);
    if (!payload) return { user: null, role: null };

    return {
      user: {
        username: payload.sub,   // "sub" holds the username per auth_routes.py
        role:     payload.role,
        dept:     payload.dept ?? null,
      },
      role: payload.role,
    };
  }, []);
}