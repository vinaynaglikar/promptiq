import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext(null);
const rawBase = (import.meta.env.VITE_API_URL || 'https://promptiq-2ifl.onrender.com').trim().replace(/\/+$/, '');
const API_BASE = rawBase.includes('promptiq-2if1') ? rawBase.replace('promptiq-2if1', 'promptiq-2ifl') : rawBase;

async function parseResponse(res, fallbackMsg) {
  const text = await res.text();
  let data = {};
  try {
    data = text ? JSON.parse(text) : {};
  } catch {
    data = {};
  }

  if (!res.ok) {
    const msg = data.error?.message || data.detail || (res.status === 409 ? 'An account with this email already exists' : `${fallbackMsg} (${res.status})`);
    throw new Error(msg);
  }
  return data;
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('promptiq_token'));
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('promptiq_user');
    try {
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });
  const [loading, setLoading] = useState(true);

  // Validate token on mount
  useEffect(() => {
    let mounted = true;
    const verifyToken = async () => {
      if (!token) {
        setLoading(false);
        return;
      }
      try {
        const url = `${API_BASE}/api/auth/me`;
        const res = await fetch(url, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });
        if (res.ok) {
          const text = await res.text();
          const userData = text ? JSON.parse(text) : null;
          if (mounted && userData) {
            setUser(userData);
            localStorage.setItem('promptiq_user', JSON.stringify(userData));
          }
        } else {
          // Token expired or invalid
          if (mounted) {
            logout();
          }
        }
      } catch {
        // Network or offline: keep cached user
      } finally {
        if (mounted) setLoading(false);
      }
    };

    verifyToken();
    return () => {
      mounted = false;
    };
  }, [token]);

  const login = async (email, password) => {
    const url = `${API_BASE}/api/auth/login`;
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });

    const data = await parseResponse(res, 'Login failed');
    setToken(data.access_token);
    setUser(data.user);
    localStorage.setItem('promptiq_token', data.access_token);
    localStorage.setItem('promptiq_user', JSON.stringify(data.user));
    return data.user;
  };

  const register = async (email, password, fullName) => {
    const url = `${API_BASE}/api/auth/register`;
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email,
        password,
        full_name: fullName || undefined,
      }),
    });

    const data = await parseResponse(res, 'Registration failed');
    setToken(data.access_token);
    setUser(data.user);
    localStorage.setItem('promptiq_token', data.access_token);
    localStorage.setItem('promptiq_user', JSON.stringify(data.user));
    return data.user;
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('promptiq_token');
    localStorage.removeItem('promptiq_user');
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
        loading,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return ctx;
}
