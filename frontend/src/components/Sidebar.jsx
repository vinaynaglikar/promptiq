import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  SlidersHorizontal,
  LayoutDashboard,
  History,
  Home,
  Server,
  Cpu,
  User,
  LogIn,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Sidebar({ health }) {
  const location = useLocation();
  const { user, isAuthenticated } = useAuth();
  const isActive = (path) => location.pathname === path;

  const navItems = [
    { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
    { name: 'History', path: '/history', icon: History },
    { name: 'Home', path: '/', icon: Home },
  ];

  return (
    <aside className="hidden md:flex flex-col w-60 bg-surface border-r border-border shrink-0 select-none">
      {/* Brand Header */}
      <div className="h-14 flex items-center px-4 border-b border-border">
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="w-7 h-7 rounded-md bg-elevated border border-border flex items-center justify-center text-primaryText group-hover:border-neutral-400 transition-colors">
            <SlidersHorizontal className="w-3.5 h-3.5" strokeWidth={1.75} />
          </div>
          <span className="text-sm font-semibold text-primaryText tracking-tight">PromptIQ</span>
        </Link>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        <div className="px-2 pt-2 pb-1.5 text-xs font-normal text-mutedText">
          Workspace
        </div>
        {navItems.map((item) => {
          const Icon = item.icon;
          const active = isActive(item.path);
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center gap-2.5 px-2.5 h-8 rounded-md text-xs transition-colors ${
                active
                  ? 'bg-elevated text-primaryText font-medium border border-border shadow-xs'
                  : 'text-secondaryText hover:text-primaryText hover:bg-elevated'
              }`}
            >
              <Icon
                className={`w-4 h-4 ${active ? 'text-primaryText' : 'text-mutedText'}`}
                strokeWidth={1.5}
              />
              <span>{item.name}</span>
            </Link>
          );
        })}
      </nav>

      {/* User Session & Status Footer */}
      <div className="p-3 border-t border-border bg-surface space-y-2">
        {/* User Account Tile */}
        {isAuthenticated ? (
          <div className="px-2.5 py-1.5 rounded-md bg-elevated border border-border flex items-center justify-between text-xs">
            <div className="flex items-center gap-2 min-w-0">
              <div className="w-5 h-5 rounded-full bg-surface border border-border flex items-center justify-center text-primaryText shrink-0">
                <User className="w-3 h-3 text-mutedText" strokeWidth={1.5} />
              </div>
              <span className="text-xs text-primaryText font-medium truncate" title={user.email}>
                {user.full_name || user.email.split('@')[0]}
              </span>
            </div>
            <span className="text-[10px] font-mono text-emerald-700 bg-emerald-50 px-1 py-0.2 rounded border border-emerald-200">
              user
            </span>
          </div>
        ) : (
          <Link
            to="/login"
            className="px-2.5 py-1.5 rounded-md bg-elevated border border-border flex items-center justify-between text-xs text-secondaryText hover:text-primaryText hover:bg-neutral-200/50 transition-colors"
          >
            <span className="flex items-center gap-1.5">
              <LogIn className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />
              <span>Offline guest</span>
            </span>
            <span className="text-[10px] text-mutedText underline">Sign in</span>
          </Link>
        )}

        {/* Engine and Server Health */}
        <div className="p-2.5 rounded-md bg-elevated border border-border space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="text-secondaryText font-normal flex items-center gap-1.5">
              <Server className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />
              Backend
            </span>
            <span className="inline-flex items-center gap-1.5 text-xs font-mono text-secondaryText">
              <span
                className={`w-1.5 h-1.5 rounded-full ${
                  health.online ? 'bg-emerald-600' : 'bg-rose-500'
                }`}
              />
              {health.online ? 'online' : 'offline'}
            </span>
          </div>

          <div className="flex items-center justify-between text-xs pt-1.5 border-t border-border">
            <span className="text-secondaryText font-normal flex items-center gap-1.5">
              <Cpu className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />
              Local AI
            </span>
            <span className="text-xs font-mono text-mutedText">
              {health.ollamaAvailable ? 'ready' : 'inactive'}
            </span>
          </div>
        </div>

        <p className="text-[11px] text-center text-mutedText">
          PromptIQ v1.0
        </p>
      </div>
    </aside>
  );
}
