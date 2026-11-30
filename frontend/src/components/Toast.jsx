import React from 'react';
import { AlertCircle, CheckCircle, X } from 'lucide-react';

export default function Toast({ message, type = 'info', onClose }) {
  if (!message) return null;

  const isError = type === 'error';
  return (
    <div className="fixed bottom-4 right-4 z-50 max-w-sm w-full">
      <div
        className={`p-3.5 rounded-lg border shadow-card bg-surface flex items-start gap-2.5 ${
          isError ? 'border-rose-200' : 'border-border'
        }`}
      >
        {isError ? (
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" strokeWidth={1.5} />
        ) : (
          <CheckCircle className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" strokeWidth={1.5} />
        )}
        <div className="flex-1 text-xs">
          <p className="font-medium text-primaryText">{isError ? 'Notice' : 'Success'}</p>
          <p className="text-secondaryText leading-relaxed mt-0.5">{message}</p>
        </div>
        {onClose && (
          <button
            onClick={onClose}
            className="text-mutedText hover:text-primaryText transition-colors p-0.5"
            aria-label="Dismiss"
          >
            <X className="w-3.5 h-3.5" strokeWidth={1.5} />
          </button>
        )}
      </div>
    </div>
  );
}
