import React, { useState } from "react";
import { jwtDecode } from "jwt-decode";
import { loginUser } from "../services/authService";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { Eye, EyeOff, Lock, User, Sparkles, ArrowLeft } from "lucide-react";

import AppBackground from "../components/AppBackground";
import GradientButton from "../components/GradientButton";
import Card from "../components/Card";

export default function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();

  const queryParams = new URLSearchParams(location.search);
  const expired = queryParams.get("expired");

  const [formData, setFormData] = useState({
    username: "",
    password: "",
  });

  const [showPassword, setShowPassword] = useState(false);
  const [errors, setErrors] = useState({});

  const handleSubmit = async (e) => {
    e.preventDefault();

    const newErrors = {};
    if (!formData.username.trim())
      newErrors.username = "Username is required";
    if (!formData.password.trim())
      newErrors.password = "Password is required";

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    try {
      const response = await loginUser(formData);
      const token = response.data.access_token;

      localStorage.setItem("access_token", token);

      const decoded = jwtDecode(token);
      const role = decoded.role;

      if (role === "admin") {
        navigate("/admin-dashboard");
      } else if (role === "authority") {
        navigate("/authority-dashboard");
      } else {
        navigate("/citizen-feedpage");
      }

    } catch (error) {
      setErrors({ password: "Invalid username or password" });
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: "" }));
    }
  };

  return (
    <AppBackground>
      <div className="flex items-center justify-center min-h-screen px-6 py-12">
          <div className="w-full max-w-md animate-fade-in-up">
              <Card>
                  {/* Header */}
                  <div className="text-center mb-8">
                    <div className="inline-flex items-center justify-center w-14 h-14 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 mb-4">
                      <Sparkles className="w-6 h-6 text-white" />
                    </div>
                    <h1 className="text-2xl font-bold text-white mb-2">
                      Welcome Back
                    </h1>
                    <p className="text-slate-400 text-sm">
                      Sign in to access your dashboard
                    </p>
                  </div>
                  {expired && (
                    <div className="mb-4 text-red-400 text-sm text-center">
                      Session expired. Please login again.
                    </div>
                  )}
                  {/* Form */}
                  <form onSubmit={handleSubmit} className="space-y-6">
                    {/* Username */}
                    <div>
                      <label className="block text-slate-300 text-sm mb-2">
                        Username
                      </label>
                      <div className="relative">
                        <User className="absolute left-4 top-3.5 w-5 h-5 text-slate-400" />
                        <input
                          type="text"
                          name="username"
                          value={formData.username}
                          onChange={handleChange}
                          className={`w-full pl-12 pr-4 py-3 bg-slate-800/50 border ${
                            errors.username ? "border-red-500" : "border-slate-700"
                          } rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition`}
                          placeholder="Enter your username"
                        />
                      </div>
                      {errors.username && (
                        <p className="mt-2 text-sm text-red-400">
                          {errors.username}
                        </p>
                      )}
                    </div>
                    {/* Password */}
                    <div>
                      <label className="block text-slate-300 text-sm mb-2">
                        Password
                      </label>
                      <div className="relative">
                        <Lock className="absolute left-4 top-3.5 w-5 h-5 text-slate-400" />
                        <input
                          type={showPassword ? "text" : "password"}
                          name="password"
                          value={formData.password}
                          onChange={handleChange}
                          className={`w-full pl-12 pr-12 py-3 bg-slate-800/50 border ${
                            errors.password ? "border-red-500" : "border-slate-700"
                          } rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition`}
                          placeholder="Enter your password"
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword(!showPassword)}
                          className="absolute right-4 top-3 text-slate-400 hover:text-white transition"
                        >
                          {showPassword ? (
                            <EyeOff className="w-5 h-5" />
                          ) : (
                            <Eye className="w-5 h-5" />
                          )}
                        </button>
                      </div>
                      {errors.password && (
                        <p className="mt-2 text-sm text-red-400">
                          {errors.password}
                        </p>
                      )}
                    </div>
                    {/* Button */}
                    <GradientButton type="submit" variant="default" size="md" fullWidth>
                      Sign In
                    </GradientButton>
                  </form>
                  {/* Footer */}
                  <div className="mt-6 text-center text-sm text-slate-400">
                    Don't have an account?{" "}
                    <Link
                      to="/register"
                      className="text-blue-400 hover:text-blue-300 font-medium"
                    >
                      Sign Up
                    </Link>
                  </div>
                  {/* Back Link */}
                  <div className="mt-6 text-center">
                    <Link
                      to="/"
                      className="inline-flex items-center gap-2 text-sm text-slate-400 hover:text-white transition group"
                    >
                      <ArrowLeft className="w-4 h-4 group-hover:-translate-x-1 transition-transform" />
                      Back to CivicPulse
                    </Link>
                  </div>
              </Card>
          </div>
      </div>
    </AppBackground>
  );
}
