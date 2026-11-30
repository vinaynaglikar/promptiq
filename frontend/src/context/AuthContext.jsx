import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext(null);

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
        const res = await fetch('/api/auth/me', {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });
        if (res.ok) {
          const userData = await res.json();
          if (mounted) {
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
    const res = await fetch('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });

    const data = await res.json();
    if (!res.ok) {
      const msg = data.error?.message || data.detail || 'Login failed';
      throw new Error(msg);
    }

    setToken(data.access_token);
    setUser(data.user);
    localStorage.setItem('promptiq_token', data.access_token);
    localStorage.setItem('promptiq_user', JSON.stringify(data.user));
    return data.user;
  };

  const register = async (email, password, fullName) => {
    const res = await fetch('/api/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email,
        password,
        full_name: fullName || undefined,
      }),
    });

    const data = await res.json();
    if (!res.ok) {
      const msg = data.error?.message || data.detail || 'Registration failed';
      throw new Error(msg);
    }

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
