
import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ProtectedRoute() {
  const { user, loading, authError, retryAuth } = useAuth();

  if (loading) {
    return <div className="loading-screen">Loading CareerVerse...</div>;
  }

  if (authError) {
    return (
      <div className="auth-error-screen">
        <div className="auth-error-card">
          <div className="auth-error-icon">!</div>

          <h2>Authentication issue</h2>

          <p>{authError}</p>

          <button onClick={() => void retryAuth()}>
            Try Again
          </button>

          <p>
            <a href="/login">Return to Login</a>
          </p>
        </div>
      </div>
    );
  }

  return user ? <Outlet /> : <Navigate to="/login" replace />;
}
