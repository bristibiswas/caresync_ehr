import {
  createContext,
  useContext,
  useEffect,
  useState,
  useCallback,
  useRef,
} from "react";
import api, { setAccessToken, setOnAuthFailure } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true); // true until we've checked for an existing session
  const restoreStarted = useRef(false);

  const clearSession = useCallback(() => {
    setAccessToken(null);
    localStorage.removeItem("refresh_token");
    setUser(null);
  }, []);

  const logout = useCallback(async () => {
    const refreshToken = localStorage.getItem("refresh_token");
    try {
      if (refreshToken) {
        await api.post("/auth/logout", { refresh_token: refreshToken });
      }
    } catch {
      // ignore: we're clearing the local session regardless of server response
    } finally {
      clearSession();
    }
  }, [clearSession]);

  // client.js calls this when a refresh attempt fails (expired/revoked token),
  // so an API call failing deep inside some page can still force a clean logout
  useEffect(() => {
    setOnAuthFailure(clearSession);
  }, [clearSession]);

  const login = useCallback(async (email, password) => {
    const body = new URLSearchParams();
    body.append("username", email);
    body.append("password", password);

    const { data } = await api.post("/auth/login", body, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });

    setAccessToken(data.access_token);
    localStorage.setItem("refresh_token", data.refresh_token);

    const { data: me } = await api.get("/auth/me");
    setUser(me);
    return me;
  }, []);

  // On first mount, try to restore a session from the stored refresh token.
  useEffect(() => {
    if (restoreStarted.current) return; // StrictMode runs effects twice; refresh must run once
    restoreStarted.current = true;

    async function restoreSession() {
      const refreshToken = localStorage.getItem("refresh_token");
      if (!refreshToken) {
        setIsLoading(false);
        return;
      }
      try {
        const { data } = await api.post("/auth/refresh", {
          refresh_token: refreshToken,
        });
        setAccessToken(data.access_token);
        localStorage.setItem("refresh_token", data.refresh_token);
        const { data: me } = await api.get("/auth/me");
        setUser(me);
      } catch {
        clearSession();
      } finally {
        setIsLoading(false);
      }
    }

    restoreSession();
  }, [clearSession]);

  return (
    <AuthContext.Provider value={{ user, isLoading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
