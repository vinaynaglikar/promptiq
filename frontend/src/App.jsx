import React from 'react';
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import ImproveResults from './pages/ImproveResults';
import History from './pages/History';
import Login from './pages/Login';
import { AuthProvider, useAuth } from './context/AuthContext';
import { useHealth } from './hooks/useHealth';

function ProtectedRoute({ children }) {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background text-xs text-mutedText">
        <span>Checking authentication...</span>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return children;
}

function AppLayout() {
  const health = useHealth();
  const { isAuthenticated, loading } = useAuth();
  const location = useLocation();

  // If on /login or unauthenticated, show focused view
  if (!loading && (!isAuthenticated || location.pathname === '/login')) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    );
  }

  return (
    <div className="min-h-screen flex bg-background text-primaryText selection:bg-neutral-200">
      <Sidebar health={health} />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar health={health} />

        <main className="flex-1">
          <Routes>
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Dashboard health={health} />
                </ProtectedRoute>
              }
            />
            <Route
              path="/improve"
              element={
                <ProtectedRoute>
                  <ImproveResults />
                </ProtectedRoute>
              }
            />
            <Route
              path="/history"
              element={
                <ProtectedRoute>
                  <History />
                </ProtectedRoute>
              }
            />
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/login" element={<Navigate to="/dashboard" replace />} />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </main>

        <footer className="w-full border-t border-border bg-surface py-5 px-6 text-xs text-mutedText">
          <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-3 text-center sm:text-left">
            <span>PromptIQ &copy; {new Date().getFullYear()}</span>
            <span className="text-[11px] text-mutedText">
              Deterministic heuristic prompt evaluation and structural conflict detection
            </span>
          </div>
        </footer>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppLayout />
      </AuthProvider>
    </BrowserRouter>
  );
}
