import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Navbar from './components/Navbar';
import Landing from './pages/Landing';
import Dashboard from './pages/Dashboard';
import ImproveResults from './pages/ImproveResults';
import History from './pages/History';
import Login from './pages/Login';
import { AuthProvider } from './context/AuthContext';
import { useHealth } from './hooks/useHealth';

export default function App() {
  const health = useHealth();

  return (
    <BrowserRouter>
      <AuthProvider>
        <div className="min-h-screen flex bg-background text-primaryText selection:bg-neutral-200">
          <Sidebar health={health} />

          {/* Main Content Area */}
          <div className="flex-1 flex flex-col min-w-0">
            <Navbar health={health} />

            <main className="flex-1">
              <Routes>
                <Route path="/" element={<Landing />} />
                <Route path="/dashboard" element={<Dashboard health={health} />} />
                <Route path="/improve" element={<ImproveResults />} />
                <Route path="/history" element={<History />} />
                <Route path="/login" element={<Login />} />
                <Route path="*" element={<Navigate to="/" replace />} />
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
      </AuthProvider>
    </BrowserRouter>
  );
}
