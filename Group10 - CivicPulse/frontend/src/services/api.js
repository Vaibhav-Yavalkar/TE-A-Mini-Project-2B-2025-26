import axios from "axios";

const API_URL = "http://127.0.0.1:8000";

const api = axios.create({
    baseURL: API_URL,
})

// Attach token to every request
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem("access_token");

        if(token) {
            config.headers.Authorization = `Bearer ${token}`;
        }

        return config;
    },
    (error) => Promise.reject(error)
);

// Handle expired/incalid token
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 403) {
            window.location.href = "/unauthorized";
        }

        if(error.response && error.response.status === 401) {
            localStorage.removeItem("access_token");
            window.location.href = "/login?expired=true";
        }

        return Promise.reject(error);
    }
);

export default api;