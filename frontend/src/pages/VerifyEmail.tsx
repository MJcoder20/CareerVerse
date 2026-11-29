
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { supabase } from "../lib/supabase";
import { authService } from "../services/auth";

export default function VerifyEmail() {
  const [loading, setLoading] = useState(true);
  const [success, setSuccess] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function verify() {
      try {
        // Supabase processes the confirmation callback and establishes
        // the session automatically when the link is valid.
        const {
          data: { session },
          error,
        } = await supabase.auth.getSession();

        if (error) throw error;

        if (!session) {
          throw new Error(
            "No active session was found. The link may have expired or already been used."
          );
        }

        await authService.syncProfile();

        if (!cancelled) {
          setSuccess(true);
          setMessage(
            "Your email has been verified and your CareerVerse account is ready."
          );
        }
      } catch (err) {
        if (!cancelled) {
          setSuccess(false);
          setMessage(
            err instanceof Error
              ? err.message
              : "Verification failed. Please try again."
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    void verify();

    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <main className="auth-page">
      <section className="auth-card">
        <Link to="/" className="brand">
          CareerVerse<span>.</span>
        </Link>

        {loading ? (
          <>
            <h1>Verifying your email...</h1>
            <p className="subtitle">
              Please wait while we activate your account.
            </p>
          </>
        ) : (
          <>
            <h1>{success ? "Email verified!" : "Verification failed"}</h1>

            <p className={success ? "success-message" : "error-message"}>
              {message}
            </p>

            <p className="auth-footer">
              {success ? (
                <>
                  Your account is ready.{" "}
                  <Link to="/dashboard">Go to CareerVerse</Link>
                </>
              ) : (
                <>
                  Return to the <Link to="/login">login page</Link> and try
                  again.
                </>
              )}
            </p>
          </>
        )}
      </section>
    </main>
  );
}
