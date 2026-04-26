import { Routes, Route } from "react-router-dom";
import Login from "./auth/Login";
import Register from "./auth/Register";
import ProtectedRoute from "./auth/ProtectedRoute";

import AdminDashboard from "./pages/Admin/AdminDashboard";
import AdminAnalyticsPage from "./pages/Admin/AdminAnalyticsPage";
import ManageUsersPage from "./pages/Admin/ManageUsersPage";
import AuthorityDashboard from "./pages/Authority/AuthorityDashboard";
import CitizenFeedPage from "./pages/Citizen/CitizenFeedPage";
import ReportIssuePage from "./pages/Citizen/ReportIssuePage";
import MyPostsPage from "./pages/Citizen/MyPostsPage";
import CitizenProfilePage from "./pages/Citizen/CitizenProfilePage";


import Unauthorized from "./pages/Unauthorized";
import Landing from "./pages/Landing";

function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/unauthorized" element={<Unauthorized />} />

      <Route
        path="/admin-dashboard"
        element={
          <ProtectedRoute requiredRole="admin">
            <AdminDashboard />
          </ProtectedRoute>
        }
      />

      <Route
        path="/authority-dashboard"
        element={
          <ProtectedRoute requiredRole="authority">
            <AuthorityDashboard />
          </ProtectedRoute>
        }
      />

      <Route
        path="/citizen-feedpage"
        element={
          <ProtectedRoute requiredRole="citizen">
            <CitizenFeedPage />
          </ProtectedRoute>
        }
      />

      <Route path="/create-issue" 
      element={
        <ProtectedRoute requiredRole="citizen">
          <ReportIssuePage />
        </ProtectedRoute>
      } />

      <Route path="/myposts" 
      element={
        <ProtectedRoute role="citizen">
          <MyPostsPage />
        </ProtectedRoute>
    } />

      <Route path="/profile" 
      element={
        <ProtectedRoute role="citizen">
          <CitizenProfilePage />
        </ProtectedRoute>
    } />

      <Route path="/analytics" 
      element={
        <ProtectedRoute role="admin">
          <AdminAnalyticsPage  />
        </ProtectedRoute>
    } />

    <Route path="/users" element={
      <ProtectedRoute requiredRole="admin">
        <ManageUsersPage />
      </ProtectedRoute>
    } />
    </Routes>
  );
}

export default App;
