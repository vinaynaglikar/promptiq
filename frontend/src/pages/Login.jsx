import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { SlidersHorizontal, Loader2, ArrowRight } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Login() {
  const navigate = useNavigate();
  const { login, register, isAuthenticated } = useAuth();

  const [mode, setMode] = useState('login'); // 'login' | 'register'
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // If already authenticated, redirect to dashboard
  if (isAuthenticated) {
    navigate('/dashboard', { replace: true });
    return null;
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    const trimmedEmail = email.trim();
    if (!trimmedEmail || !password) {
      setError('Please provide both email and password.');
      return;
    }

    if (mode === 'register' && password.length < 6) {
      setError('Password must be at least 6 characters.');
      return;
    }

    setLoading(true);
    try {
      if (mode === 'login') {
        await login(trimmedEmail, password);
      } else {
        await register(trimmedEmail, password, fullName.trim());
      }
      navigate('/dashboard');
    } catch (err) {
      setError(err.message || 'Authentication failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[80vh] flex flex-col justify-center items-center px-4 py-12">
      <div className="w-full max-w-sm space-y-6">
        {/* Brand header */}
        <div className="text-center space-y-2">
          <div className="inline-flex items-center justify-center w-10 h-10 rounded-lg bg-elevated border border-border text-primaryText mb-1">
            <SlidersHorizontal className="w-5 h-5" strokeWidth={1.75} />
          </div>
          <h1 className="text-xl font-semibold text-primaryText tracking-tight">
            {mode === 'login' ? 'Sign in to PromptIQ' : 'Create PromptIQ account'}
          </h1>
          <p className="text-xs text-secondaryText">
            {mode === 'login'
              ? 'Access saved evaluations and cloud history'
              : 'Save and synchronize your prompts across sessions'}
          </p>
        </div>

        {/* Auth Card */}
        <div className="bg-surface rounded-xl border border-border p-6 shadow-card space-y-4">
          {/* Mode Switcher Tabs */}
          <div className="grid grid-cols-2 p-1 bg-elevated rounded-lg border border-border text-xs">
            <button
              type="button"
              onClick={() => {
                setMode('login');
                setError('');
              }}
              className={`py-1.5 rounded-md font-medium transition-colors ${
                mode === 'login'
                  ? 'bg-surface text-primaryText shadow-xs'
                  : 'text-secondaryText hover:text-primaryText'
              }`}
            >
              Sign in
            </button>
            <button
              type="button"
              onClick={() => {
                setMode('register');
                setError('');
              }}
              className={`py-1.5 rounded-md font-medium transition-colors ${
                mode === 'register'
                  ? 'bg-surface text-primaryText shadow-xs'
                  : 'text-secondaryText hover:text-primaryText'
              }`}
            >
              Create account
            </button>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-3 pt-1">
            {mode === 'register' && (
              <div className="space-y-1">
                <label className="text-xs font-medium text-primaryText block">
                  Full name
                </label>
                <input
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="e.g. Alex Chen"
                  className="w-full px-3 py-2 text-xs rounded-md border border-border bg-surface text-primaryText focus:border-neutral-400 focus:outline-none"
                />
              </div>
            )}

            <div className="space-y-1">
              <label className="text-xs font-medium text-primaryText block">
                Email address
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@example.com"
                className="w-full px-3 py-2 text-xs rounded-md border border-border bg-surface text-primaryText focus:border-neutral-400 focus:outline-none"
              />
            </div>

            <div className="space-y-1">
              <label className="text-xs font-medium text-primaryText block">
                Password
              </label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder={mode === 'register' ? 'At least 6 characters' : 'Enter password'}
                className="w-full px-3 py-2 text-xs rounded-md border border-border bg-surface text-primaryText focus:border-neutral-400 focus:outline-none"
              />
            </div>

            {error && (
              <p className="text-xs text-rose-600 flex items-center gap-1.5 pt-1" role="alert">
                <span className="w-1.5 h-1.5 rounded-full bg-rose-600 shrink-0" />
                <span>{error}</span>
              </p>
            )}

            <div className="pt-2">
              <button
                type="submit"
                disabled={loading}
                className="w-full h-9 rounded-md bg-primary text-white text-xs font-medium hover:bg-neutral-800 transition-colors flex items-center justify-center gap-2 disabled:opacity-50"
              >
                {loading ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" strokeWidth={1.5} />
                    <span>Processing...</span>
                  </>
                ) : (
                  <span>{mode === 'login' ? 'Sign in' : 'Create account'}</span>
                )}
              </button>
            </div>
          </form>

          {/* Continue as guest */}
          <div className="pt-2 border-t border-border text-center">
            <Link
              to="/dashboard"
              className="inline-flex items-center gap-1 text-xs text-secondaryText hover:text-primaryText transition-colors"
            >
              <span>Continue as guest (offline mode)</span>
              <ArrowRight className="w-3 h-3" strokeWidth={1.5} />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
