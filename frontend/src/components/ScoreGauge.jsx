import React from 'react';

export default function ScoreGauge({ score, label, size = 144, delta = null }) {
  const radius = 52;
  const strokeWidth = 6;
  const circumference = 2 * Math.PI * radius;
  const clampedScore = Math.max(0, Math.min(100, score || 0));
  const strokeDashoffset = circumference - (clampedScore / 100) * circumference;

  let strokeColor = '#DC2626';
  if (clampedScore >= 70) {
    strokeColor = '#16A34A';
  } else if (clampedScore >= 40) {
    strokeColor = '#D97706';
  }

  return (
    <div className="flex flex-col items-center justify-center relative select-none">
      <div
        className="relative flex items-center justify-center"
        style={{ width: size, height: size }}
      >
        <svg width={size} height={size} className="transform -rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke="#E4E4E7"
            strokeWidth={strokeWidth}
            className="fill-none"
          />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke={strokeColor}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            className="fill-none transition-[stroke-dashoffset] duration-500 ease-out"
          />
        </svg>

        {/* Center score readout */}
        <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className="text-2xl font-mono font-medium tabular-nums text-primaryText">
            {clampedScore}
          </span>
          <span className="text-[11px] font-mono text-mutedText">
            /100
          </span>
          {delta !== null && (
            <span
              className={`text-[11px] font-mono tabular-nums px-1.5 py-0.5 rounded border mt-0.5 ${delta > 0
                  ? 'border-emerald-200 text-emerald-700 bg-emerald-50'
                  : delta < 0
                    ? 'border-rose-200 text-rose-700 bg-rose-50'
                    : 'border-border text-mutedText bg-elevated'
                }`}
            >
              {delta > 0 ? `+${delta}` : delta}
            </span>
          )}
        </div>
      </div>

      {label && (
        <span className="mt-2 text-xs font-mono text-secondaryText px-2 py-0.5 rounded-md border border-border bg-elevated">
          {label}
        </span>
      )}
    </div>
  );
}
