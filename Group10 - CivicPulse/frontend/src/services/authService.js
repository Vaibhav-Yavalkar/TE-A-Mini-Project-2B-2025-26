import api from "./api";

export const registerUser = (data) =>
    api.post("/register", data);

export const loginUser = (data) =>
    api.post("/login", data);

export const getMe        = ()     => api.get("/me");


// ── Admin user management ─────────────────────────────────────────────────────
export const getUsers    = (params = {}) => api.get("/admin/users",  { params });
export const createUser  = (data)        => api.post("/admin/users", data);