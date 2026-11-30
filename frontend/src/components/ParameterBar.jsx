import React from 'react';

const PARAM_META = {
  clarity: { label: 'Clarity', weight: '25%', desc: 'Instruction understandable and grammatically structured' },
  specificity: { label: 'Specificity', weight: '20%', desc: 'Concrete detail, specific scope, and explicit terminology' },
  context: { label: 'Context', weight: '20%', desc: 'Background framing, persona/role scenario, and setting' },
  constraints: { label: 'Constraints', weight: '15%', desc: 'Negative rules, boundaries, and limit specifications' },
  output_format: { label: 'Output format', weight: '20%', desc: 'Specified output structure, tone, or schema' },
};

export default function ParameterBar({ name, score, delta = null }) {
  const meta = PARAM_META[name] || { label: name, weight: '', desc: '' };
  const clamped = Math.max(0, Math.min(100, score || 0));

  let barColor = 'bg-rose-500';
  if (clamped >= 70) {
    barColor = 'bg-emerald-600';
  } else if (clamped >= 40) {
    barColor = 'bg-amber-500';
  }

  return (
    <div
      className="p-3 rounded-lg border border-border bg-surface space-y-1.5"
      title={`${meta.label}: ${meta.desc}`}
    >
      <div className="flex items-center justify-between text-xs">
        <div className="flex items-center gap-1.5">
          <span className="font-medium text-primaryText">{meta.label}</span>
          <span className="text-[11px] font-mono text-mutedText">({meta.weight})</span>
        </div>
        <div className="flex items-center gap-2">
          {delta !== null && (
            <span
              className={`text-[11px] font-mono tabular-nums px-1 py-0.2 rounded ${
                delta > 0
                  ? 'text-emerald-700'
                  : delta < 0
                  ? 'text-rose-700'
                  : 'text-mutedText'
              }`}
            >
              {delta > 0 ? `+${delta}` : delta}
            </span>
          )}
          <span className="font-mono text-xs tabular-nums text-secondaryText">
            {clamped}/100
          </span>
        </div>
      </div>

      {/* Progress bar track */}
      <div className="w-full bg-elevated h-1.5 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-[width] duration-500 ease-out ${barColor}`}
          style={{ width: `${clamped}%` }}
        />
      </div>

      <p className="text-[11px] text-mutedText line-clamp-1">
        {meta.desc}
      </p>
    </div>
  );
}
