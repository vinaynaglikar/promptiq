import React from 'react';
import { Copy, Check, AlertCircle } from 'lucide-react';
import { useCopy } from '../hooks/useCopy';

export default function CopyButton({ text, className = '' }) {
  const { copied, error, copy } = useCopy();

  return (
    <div className="relative inline-block">
      <button
        type="button"
        onClick={() => copy(text)}
        className={`h-8 px-3 rounded-md text-xs font-medium flex items-center gap-1.5 transition-colors border ${
          copied
            ? 'bg-elevated border-emerald-300 text-emerald-700'
            : error
            ? 'bg-elevated border-rose-300 text-rose-700'
            : 'bg-primary text-white border-primary hover:bg-neutral-800'
        } ${className}`}
      >
        {copied ? (
          <>
            <Check className="w-3.5 h-3.5 text-emerald-700" strokeWidth={1.5} />
            <span>Copied</span>
          </>
        ) : error ? (
          <>
            <AlertCircle className="w-3.5 h-3.5 text-rose-700" strokeWidth={1.5} />
            <span>Copy failed</span>
          </>
        ) : (
          <>
            <Copy className="w-3.5 h-3.5" strokeWidth={1.5} />
            <span>Copy improved prompt</span>
          </>
        )}
      </button>

      {error && (
        <div className="absolute top-full mt-1 left-0 z-50 text-[11px] text-rose-700 bg-surface border border-rose-200 px-2.5 py-1 rounded-md shadow-card whitespace-nowrap">
          Failed to copy. Please copy manually.
        </div>
      )}
    </div>
  );
}
