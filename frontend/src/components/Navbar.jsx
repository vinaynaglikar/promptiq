import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  SlidersHorizontal,
  LayoutDashboard,
  History,
  Home,
  Menu,
  X,
  User,
  LogOut,
} from 'lucide-react';
import StatusChip from './StatusChip';
import { useAuth } from '../context/AuthContext';

export default function Navbar({ health }) {
  const location = useLocation();
  const { user, isAuthenticated, logout } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const isActive = (path) => location.pathname === path;

  // Breadcrumb / page title derivation
  const getPageTitle = () => {
    if (location.pathname === '/dashboard') return 'Dashboard';
    if (location.pathname === '/history') return 'History';
    if (location.pathname === '/improve') return 'Improvement';
    if (location.pathname === '/login') return 'Account';
    return 'Overview';
  };

  return (
    <header className="sticky top-0 z-30 w-full bg-surface border-b border-border">
      <div className="h-14 px-4 sm:px-6 flex items-center justify-between">
        {/* Left: Mobile Brand & Desktop Breadcrumbs */}
        <div className="flex items-center gap-3">
          {/* Mobile brand icon */}
          <Link to="/" className="md:hidden flex items-center gap-2">
            <div className="w-7 h-7 rounded-md bg-elevated border border-border flex items-center justify-center text-primaryText">
              <SlidersHorizontal className="w-3.5 h-3.5" strokeWidth={1.75} />
            </div>
            <span className="text-sm font-semibold text-primaryText">PromptIQ</span>
          </Link>

          {/* Desktop breadcrumb */}
          <div className="hidden md:flex items-center gap-2 text-xs">
            <span className="text-mutedText">PromptIQ</span>
            <span className="text-border">/</span>
            <span className="text-primaryText font-medium">{getPageTitle()}</span>
          </div>
        </div>

        {/* Right: Auth State, Status Badges & Mobile Menu Button */}
        <div className="flex items-center gap-3">
          <StatusChip
            online={health.online}
            ollamaAvailable={health.ollamaAvailable}
            ollamaModel={health.ollamaModel}
          />

          {/* Auth Action */}
          <div className="hidden sm:flex items-center gap-2 border-l border-border pl-3">
            {isAuthenticated ? (
              <div className="flex items-center gap-2 text-xs">
                <span className="text-secondaryText font-medium flex items-center gap-1.5" title={user.email}>
                  <User className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />
                  <span className="max-w-[120px] truncate">{user.full_name || user.email}</span>
                </span>
                <button
                  type="button"
                  onClick={logout}
                  className="h-7 px-2 rounded-md text-mutedText hover:text-rose-600 hover:bg-elevated transition-colors"
                  title="Sign out"
                >
                  <LogOut className="w-3.5 h-3.5" strokeWidth={1.5} />
                </button>
              </div>
            ) : (
              <Link
                to="/login"
                className="h-7 px-2.5 rounded-md text-xs font-medium border border-border bg-surface text-secondaryText hover:text-primaryText hover:bg-elevated flex items-center transition-colors"
              >
                Sign in
              </Link>
            )}
          </div>

          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden p-1.5 rounded-md text-secondaryText hover:text-primaryText hover:bg-elevated border border-border"
            aria-label="Toggle navigation menu"
          >
            {mobileMenuOpen ? <X className="w-4 h-4 text-primaryText" strokeWidth={1.5} /> : <Menu className="w-4 h-4 text-secondaryText" strokeWidth={1.5} />}
          </button>
        </div>
      </div>

      {/* Mobile Menu Drawer */}
      {mobileMenuOpen && (
        <div className="md:hidden border-b border-border bg-surface px-4 py-2 space-y-1 shadow-card">
          <Link
            to="/dashboard"
            onClick={() => setMobileMenuOpen(false)}
            className={`flex items-center gap-2 px-3 py-2 rounded-md text-xs ${
              isActive('/dashboard')
                ? 'bg-elevated text-primaryText font-medium border border-border'
                : 'text-secondaryText hover:text-primaryText hover:bg-elevated'
            }`}
          >
            <LayoutDashboard className="w-4 h-4" strokeWidth={1.5} />
            <span>Dashboard</span>
          </Link>
          <Link
            to="/history"
            onClick={() => setMobileMenuOpen(false)}
            className={`flex items-center gap-2 px-3 py-2 rounded-md text-xs ${
              isActive('/history')
                ? 'bg-elevated text-primaryText font-medium border border-border'
                : 'text-secondaryText hover:text-primaryText hover:bg-elevated'
            }`}
          >
            <History className="w-4 h-4" strokeWidth={1.5} />
            <span>History</span>
          </Link>
          <Link
            to="/"
            onClick={() => setMobileMenuOpen(false)}
            className={`flex items-center gap-2 px-3 py-2 rounded-md text-xs ${
              isActive('/')
                ? 'bg-elevated text-primaryText font-medium border border-border'
                : 'text-secondaryText hover:text-primaryText hover:bg-elevated'
            }`}
          >
            <Home className="w-4 h-4" strokeWidth={1.5} />
            <span>Home</span>
          </Link>
          <div className="pt-2 border-t border-border">
            {isAuthenticated ? (
              <div className="flex items-center justify-between px-3 py-1.5 text-xs text-secondaryText">
                <span className="truncate">{user.full_name || user.email}</span>
                <button
                  type="button"
                  onClick={() => {
                    logout();
                    setMobileMenuOpen(false);
                  }}
                  className="text-rose-600 font-medium"
                >
                  Sign out
                </button>
              </div>
            ) : (
              <Link
                to="/login"
                onClick={() => setMobileMenuOpen(false)}
                className="block text-center px-3 py-2 rounded-md bg-elevated text-xs font-medium text-primaryText"
              >
                Sign in
              </Link>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
