import {
  createContext,
  useContext,
  useEffect,
  useState,
  useRef,
  type ReactNode,
} from "react";
import axios from "axios";

import { supabase } from "../lib/supabase";
import { authService } from "../services/auth";
import type { LoginData, RegisterData, User } from "../types/auth";

const HAD_AUTH_SESSION_KEY = "careerverse_had_auth_session";

interface AuthContextType {
  user: User | null;
  loading: boolean;
  authError: string | null;
  retryAuth: () => Promise<void>;
  login: (data: LoginData) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [authError, setAuthError] = useState<string | null>(null);
  const invalidSessionSignOut = useRef(false);
  const userInitiatedSignOut = useRef(false);
  const unexpectedSessionExpiration = useRef(false);
  const handleAuthError = async (error: unknown) => {
    const status = axios.isAxiosError(error)
      ? error.response?.status
      : undefined;

    setUser(null);

    if (status === 401) {
      invalidSessionSignOut.current = true;

      // Set the message BEFORE signing out.
      setAuthError(
        "Your session is invalid or expired. Please sign in again."
      );

      await supabase.auth.signOut();
    } else if (status === 403) {
      setAuthError(
        "Please verify your email before accessing CareerVerse."
      );
    } else {
      setAuthError(
        "CareerVerse is temporarily unable to connect. Please try again."
      );
    }
  };

  const syncCurrentUser = async () => {
    try {
      const profile = await authService.syncProfile();
      setUser(profile);
      setAuthError(null);
    } catch (error) {
      await handleAuthError(error);
    } finally {
      setLoading(false);
    }
  };

  const retryAuth = async () => {
    setAuthError(null);
    setLoading(true);

    try {
      const {
        data: { session },
      } = await supabase.auth.getSession();

      if (!session) {
        setUser(null);
        setAuthError("Your session has expired. Please sign in again.");
        return;
      }

      await syncCurrentUser();
    } catch {
      setAuthError(
        "CareerVerse is temporarily unable to connect. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;

    const loadUser = async () => {
      try {
        const {
          data: { session },
        } = await supabase.auth.getSession();

        if (!active) return;

        if (!session) {
          setUser(null);

          const hadPreviousSession =
            localStorage.getItem(HAD_AUTH_SESSION_KEY) === "true";

          if (hadPreviousSession) {
            localStorage.removeItem(HAD_AUTH_SESSION_KEY);
            unexpectedSessionExpiration.current = true;

            setAuthError(
              "Your session has expired. Please sign in again."
            );
          } else if (!unexpectedSessionExpiration.current) {
            setAuthError(null);
          }

          setLoading(false);
          return;
        }

        // A valid session exists. Remember it.
        localStorage.setItem(HAD_AUTH_SESSION_KEY, "true");

        await syncCurrentUser();
      } catch (error) {
        if (active) await handleAuthError(error);
      } finally {
        if (active) setLoading(false);
      }



    };


    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((event, session) => {

          if (event === "SIGNED_OUT") {
            setUser(null);

            if (invalidSessionSignOut.current) {
              invalidSessionSignOut.current = false;
              unexpectedSessionExpiration.current = true;
            } else if (userInitiatedSignOut.current) {
              userInitiatedSignOut.current = false;
              unexpectedSessionExpiration.current = false;
              setAuthError(null);
            } else {
              unexpectedSessionExpiration.current = true;
              setAuthError(
                "Your session has expired. Please sign in again."
              );
            }

            setLoading(false);
            return;
          }

        if (!session) {
          setUser(null);
          setLoading(false);
          return;
        }

        if (event === "SIGNED_IN" || event === "TOKEN_REFRESHED") {
          setLoading(true);

          setTimeout(() => {
            if (active) {
              void syncCurrentUser();
            }
          }, 0);
        }
      });


    void loadUser();

    return () => {
      active = false;
      subscription.unsubscribe();
    };
  }, []);

  const login = async (data: LoginData) => {
    setLoading(true);
    setAuthError(null);

    try {
      const profile = await authService.login(data);
      localStorage.setItem(HAD_AUTH_SESSION_KEY, "true");
      unexpectedSessionExpiration.current = false;
      setUser(profile);
    } catch (error) {
      await handleAuthError(error);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  const register = async (data: RegisterData) => {
    await authService.register(data);
  };

  const logout = async () => {
    userInitiatedSignOut.current = true;

    try {
      await authService.logout();
      localStorage.removeItem(HAD_AUTH_SESSION_KEY);
      setUser(null);
      setAuthError(null);
    } catch (error) {
      userInitiatedSignOut.current = false;
      throw error;
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        authError,
        retryAuth,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }

  return context;
}