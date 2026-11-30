import React from 'react';
import { Link } from 'react-router-dom';
import { History as HistoryIcon, ArrowRight, Loader2, AlertCircle } from 'lucide-react';
import HistoryItem from '../components/HistoryItem';
import { useHistory } from '../hooks/useHistory';

export default function History() {
  const { items, total, loading, error, deleteItem } = useHistory();

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-baseline justify-between gap-3 border-b border-border pb-4">
        <div>
          <h1 className="text-lg font-semibold text-primaryText tracking-tight">
            Evaluation history
          </h1>
          <p className="text-xs text-secondaryText mt-0.5">
            Persistent local record of evaluated and improved prompts
          </p>
        </div>
        <span className="text-xs font-mono tabular-nums text-secondaryText px-2 py-0.5 rounded-md bg-elevated border border-border self-start sm:self-auto">
          Total: {total}
        </span>
      </div>

      {/* Error state */}
      {error && (
        <div className="p-3.5 rounded-lg bg-surface border border-rose-200 text-rose-800 text-xs flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" strokeWidth={1.5} />
          <span>{error.message || 'Failed to load evaluation history.'}</span>
        </div>
      )}

      {/* Loading state */}
      {loading ? (
        <div className="py-16 flex flex-col items-center justify-center text-mutedText space-y-2">
          <Loader2 className="w-5 h-5 animate-spin text-mutedText" strokeWidth={1.5} />
          <span className="text-xs">Loading records...</span>
        </div>
      ) : items.length === 0 ? (
        /* Empty State */
        <div className="py-16 text-center bg-surface border border-border rounded-xl p-6 space-y-3">
          <div className="w-10 h-10 rounded-md bg-elevated border border-border flex items-center justify-center mx-auto text-mutedText">
            <HistoryIcon className="w-5 h-5" strokeWidth={1.5} />
          </div>
          <div className="space-y-1">
            <h3 className="text-xs font-medium text-primaryText">No evaluations recorded</h3>
            <p className="text-xs text-mutedText max-w-sm mx-auto">
              Evaluated prompts from the dashboard appear here automatically.
            </p>
          </div>
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-1.5 h-8 px-3 rounded-md text-xs font-medium bg-primary text-white hover:bg-neutral-800 transition-colors"
          >
            <span>Go to dashboard</span>
            <ArrowRight className="w-3 h-3" strokeWidth={1.5} />
          </Link>
        </div>
      ) : (
        /* History list */
        <div className="space-y-2.5">
          {items.map((item) => (
            <HistoryItem
              key={item.id}
              item={item}
              onDelete={deleteItem}
            />
          ))}
        </div>
      )}
    </div>
  );
}
