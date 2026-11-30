import React, { useState } from 'react';
import {
  CheckCircle2,
  AlertCircle,
  Lightbulb,
  AlertTriangle,
  ChevronDown,
  ChevronUp,
  Info,
} from 'lucide-react';

export default function ResultList({ evaluation }) {
  const [detailsOpen, setDetailsOpen] = useState(false);

  if (!evaluation) return null;

  const { strengths, weaknesses, suggestions, conflicts, notices, scores, disclaimer } = evaluation;

  return (
    <div className="space-y-4" aria-live="polite">
      {/* Conflicts warning if present */}
      {conflicts && conflicts.length > 0 && (
        <div className="p-4 rounded-lg bg-surface border border-amber-200 text-xs space-y-2">
          <div className="flex items-center gap-2 font-medium text-amber-900">
            <AlertTriangle className="w-4 h-4 text-amber-600" strokeWidth={1.5} />
            <span>Detected conflicts ({conflicts.length})</span>
          </div>
          <ul className="space-y-1.5 text-secondaryText pl-5 list-disc">
            {conflicts.map((c, i) => (
              <li key={i}>
                <span className="text-primaryText">{c.description}</span>
                {c.evidence && c.evidence.length > 0 && (
                  <span className="text-mutedText font-mono text-[11px] ml-1.5 bg-elevated px-1 py-0.5 rounded border border-border">
                    {c.evidence.join(' vs ')}
                  </span>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Notices */}
      {notices && notices.length > 0 && (
        <div className="p-3 rounded-lg bg-surface border border-border text-xs flex items-start gap-2.5 text-secondaryText">
          <Info className="w-4 h-4 text-mutedText mt-0.5 shrink-0" strokeWidth={1.5} />
          <div className="space-y-1">
            {notices.map((n, i) => (
              <p key={i}>{n}</p>
            ))}
          </div>
        </div>
      )}

      {/* Grid: Strengths & Weaknesses */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Strengths */}
        <div className="bg-surface p-4 rounded-xl border border-border space-y-2.5">
          <h3 className="text-xs font-medium text-primaryText flex items-center gap-1.5">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" strokeWidth={1.75} />
            <span>Strengths</span>
          </h3>
          {strengths && strengths.length > 0 ? (
            <ul className="space-y-1.5 text-xs text-secondaryText">
              {strengths.map((str, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="text-emerald-600 font-bold">•</span>
                  <span className="leading-relaxed">{str}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-xs text-mutedText">No high-scoring signals identified.</p>
          )}
        </div>

        {/* Weaknesses */}
        <div className="bg-surface p-4 rounded-xl border border-border space-y-2.5">
          <h3 className="text-xs font-medium text-primaryText flex items-center gap-1.5">
            <AlertCircle className="w-3.5 h-3.5 text-rose-500" strokeWidth={1.75} />
            <span>Weaknesses</span>
          </h3>
          {weaknesses && weaknesses.length > 0 ? (
            <ul className="space-y-1.5 text-xs text-secondaryText">
              {weaknesses.map((w, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="text-rose-500 font-bold">•</span>
                  <span className="leading-relaxed">{w}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-xs text-mutedText">No critical weak areas identified.</p>
          )}
        </div>
      </div>

      {/* Suggestions for improvement */}
      <div className="bg-surface p-4 rounded-xl border border-border space-y-2.5">
        <h3 className="text-xs font-medium text-primaryText flex items-center gap-1.5">
          <Lightbulb className="w-3.5 h-3.5 text-amber-600" strokeWidth={1.75} />
          <span>Suggestions for improvement</span>
        </h3>
        {suggestions && suggestions.length > 0 ? (
          <ul className="space-y-2 text-xs text-secondaryText">
            {suggestions.map((s, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-mutedText font-mono text-xs">{idx + 1}.</span>
                <span className="leading-relaxed text-primaryText">{s}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-xs text-mutedText">No suggestions generated.</p>
        )}
      </div>

      {/* Accordion: Detailed heuristic breakdown */}
      {scores && (
        <div className="bg-surface rounded-xl border border-border overflow-hidden">
          <button
            type="button"
            onClick={() => setDetailsOpen(!detailsOpen)}
            className="w-full px-4 py-3 flex items-center justify-between text-xs font-medium text-primaryText hover:bg-elevated transition-colors"
          >
            <span>Detailed heuristic breakdown</span>
            {detailsOpen ? (
              <ChevronUp className="w-4 h-4 text-mutedText" strokeWidth={1.5} />
            ) : (
              <ChevronDown className="w-4 h-4 text-mutedText" strokeWidth={1.5} />
            )}
          </button>

          {detailsOpen && (
            <div className="px-4 pb-4 pt-1 space-y-2.5 border-t border-border text-xs">
              {Object.entries(scores).map(([key, data]) => (
                <div key={key} className="p-3 bg-elevated rounded-lg border border-border space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="font-medium text-primaryText capitalize">{key.replace('_', ' ')}</span>
                    <span className="font-mono text-xs text-secondaryText tabular-nums">
                      <span className="font-semibold text-primaryText">{data.score}</span>/100{' '}
                      <span className="text-mutedText">({Math.round(data.weight * 100)}% weight)</span>
                    </span>
                  </div>
                  {data.rationale && (
                    <p className="text-xs text-secondaryText leading-relaxed">{data.rationale}</p>
                  )}
                  {data.flags && data.flags.length > 0 && (
                    <div className="flex flex-wrap gap-1 pt-0.5">
                      {data.flags.map((flag, fi) => (
                        <span
                          key={fi}
                          className="px-1.5 py-0.5 rounded bg-surface text-secondaryText font-mono text-[11px] border border-border"
                        >
                          {flag}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Disclaimer */}
      {disclaimer && (
        <p className="text-[11px] text-mutedText text-center max-w-2xl mx-auto pt-2 leading-relaxed">
          {disclaimer}
        </p>
      )}
    </div>
  );
}
