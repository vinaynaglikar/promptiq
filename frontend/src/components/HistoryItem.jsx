import React, { useState } from 'react';
import { Eye, Trash2, Calendar } from 'lucide-react';

export default function HistoryItem({ item, onDelete }) {
  const [viewOpen, setViewOpen] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const formattedDate = new Date(item.created_at).toLocaleString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });

  const handleDelete = async () => {
    setDeleting(true);
    try {
      await onDelete(item.id);
      setConfirmDelete(false);
    } catch {
      setDeleting(false);
    }
  };

  const getScoreBadge = (score) => {
    if (score === null || score === undefined) return null;
    return (
      <span className="px-1.5 py-0.5 rounded-md text-xs font-mono tabular-nums border border-border bg-elevated text-primaryText">
        {score}/100
      </span>
    );
  };

  return (
    <>
      <div className="bg-surface rounded-xl border border-border p-3.5 space-y-2">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="px-2 py-0.5 rounded-md text-[11px] font-mono bg-elevated border border-border text-secondaryText">
              {item.category.replace('_', ' ')}
            </span>
            {item.target_model && item.target_model !== 'general' && (
              <span className="px-2 py-0.5 rounded-md text-[11px] font-mono bg-elevated border border-border text-secondaryText">
                {item.target_model}
              </span>
            )}
            <span className="text-xs text-mutedText flex items-center gap-1">
              <Calendar className="w-3 h-3 text-mutedText" strokeWidth={1.5} />
              {formattedDate}
            </span>
          </div>

          <div className="flex items-center gap-3">
            <div className="flex items-center gap-1.5 text-xs">
              <span className="text-mutedText">Score:</span>
              {getScoreBadge(item.original_score)}
              {item.improved_score !== null && (
                <>
                  <span className="text-mutedText">→</span>
                  {getScoreBadge(item.improved_score)}
                </>
              )}
            </div>

            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={() => setViewOpen(true)}
                className="p-1 rounded-md text-mutedText hover:text-primaryText hover:bg-elevated transition-colors"
                title="View full prompt"
              >
                <Eye className="w-3.5 h-3.5" strokeWidth={1.5} />
              </button>
              <button
                type="button"
                onClick={() => setConfirmDelete(true)}
                className="p-1 rounded-md text-mutedText hover:text-rose-600 hover:bg-elevated transition-colors"
                title="Delete evaluation"
              >
                <Trash2 className="w-3.5 h-3.5" strokeWidth={1.5} />
              </button>
            </div>
          </div>
        </div>

        <p className="text-xs text-secondaryText line-clamp-2 font-mono leading-relaxed bg-elevated p-2 rounded-md border border-border">
          {item.original_prompt}
        </p>
      </div>

      {/* Delete Confirmation Modal */}
      {confirmDelete && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-neutral-900/30 p-4">
          <div className="bg-surface border border-border rounded-xl max-w-sm w-full p-5 space-y-3 shadow-card">
            <h3 className="text-xs font-semibold text-primaryText">Confirm deletion</h3>
            <p className="text-xs text-secondaryText leading-relaxed">
              Delete this evaluation record? This action cannot be undone.
            </p>
            <div className="flex items-center justify-end gap-2 pt-1">
              <button
                type="button"
                onClick={() => setConfirmDelete(false)}
                className="h-8 px-3 rounded-md border border-border text-xs text-secondaryText hover:text-primaryText hover:bg-elevated transition-colors"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleDelete}
                disabled={deleting}
                className="h-8 px-3 rounded-md bg-rose-600 text-white text-xs font-medium hover:bg-rose-700 transition-colors disabled:opacity-50"
              >
                {deleting ? 'Deleting...' : 'Delete'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* View Modal */}
      {viewOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-neutral-900/30 p-4">
          <div className="bg-surface border border-border rounded-xl max-w-lg w-full p-5 space-y-3 shadow-card max-h-[85vh] flex flex-col">
            <div className="flex items-center justify-between border-b border-border pb-2.5">
              <span className="text-xs font-semibold text-primaryText">Evaluation detail</span>
              <button
                type="button"
                onClick={() => setViewOpen(false)}
                className="text-xs text-mutedText hover:text-primaryText"
              >
                Close
              </button>
            </div>
            <div className="overflow-y-auto space-y-3 text-xs flex-1">
              <div>
                <span className="text-[11px] text-mutedText block mb-1">Original prompt</span>
                <p className="font-mono bg-elevated p-2.5 rounded-md border border-border whitespace-pre-wrap leading-relaxed">
                  {item.original_prompt}
                </p>
              </div>
              {item.improved_prompt && (
                <div>
                  <span className="text-[11px] text-mutedText block mb-1">Improved prompt</span>
                  <p className="font-mono bg-elevated p-2.5 rounded-md border border-border whitespace-pre-wrap leading-relaxed">
                    {item.improved_prompt}
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
