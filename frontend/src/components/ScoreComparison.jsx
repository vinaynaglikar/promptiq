import React from 'react';
import ScoreGauge from './ScoreGauge';
import ParameterBar from './ParameterBar';

export default function ScoreComparison({ originalEval, improvedEval }) {
  if (!originalEval || !improvedEval) return null;

  const origScore = originalEval.overall_score;
  const imprScore = improvedEval.overall_score;
  const overallDelta = imprScore - origScore;

  const params = ['clarity', 'specificity', 'context', 'constraints', 'output_format'];

  return (
    <div className="bg-surface rounded-xl border border-border p-5 space-y-5">
      <div>
        <h3 className="text-xs font-semibold text-primaryText">Score comparison</h3>
        <p className="text-xs text-secondaryText mt-0.5">
          {overallDelta > 0
            ? `Structure improved by +${overallDelta} points overall`
            : overallDelta === 0
            ? 'Score remains optimal'
            : `Delta: ${overallDelta} points`}
        </p>
      </div>

      {/* Dual Gauges */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 items-center justify-center">
        <div className="flex flex-col items-center p-4 rounded-lg bg-elevated border border-border">
          <span className="text-xs text-secondaryText mb-2">
            Original prompt
          </span>
          <ScoreGauge score={origScore} label={originalEval.label} size={128} />
        </div>

        <div className="flex flex-col items-center p-4 rounded-lg bg-elevated border border-border">
          <span className="text-xs text-primaryText font-medium mb-2">
            Improved prompt
          </span>
          <ScoreGauge score={imprScore} label={improvedEval.label} size={128} delta={overallDelta} />
        </div>
      </div>

      {/* Per-Parameter Comparison */}
      <div className="space-y-2 pt-1">
        <h4 className="text-xs font-medium text-primaryText">
          Parameter deltas
        </h4>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
          {params.map((p) => {
            const pOrig = originalEval.scores[p]?.score || 0;
            const pImpr = improvedEval.scores[p]?.score || 0;
            const delta = pImpr - pOrig;
            return (
              <ParameterBar
                key={p}
                name={p}
                score={pImpr}
                delta={delta}
              />
            );
          })}
        </div>
      </div>
    </div>
  );
}
