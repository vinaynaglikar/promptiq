import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Wand2, Loader2, AlertCircle } from 'lucide-react';
import PromptEditor from '../components/PromptEditor';
import ScoreGauge from '../components/ScoreGauge';
import ParameterBar from '../components/ParameterBar';
import ResultList from '../components/ResultList';
import { useEvaluate } from '../hooks/useEvaluate';
import { useImprove } from '../hooks/useImprove';

export default function Dashboard({ health }) {
  const navigate = useNavigate();
  const [prompt, setPrompt] = useState('');
  const [category, setCategory] = useState('coding');
  const [targetModel, setTargetModel] = useState('general');
  const [inlineError, setInlineError] = useState('');
  const [useLocalAi, setUseLocalAi] = useState(false);

  const { evaluate, clear: clearEval, result: evalResult, loading: evalLoading } = useEvaluate();
  const { improve, loading: improveLoading } = useImprove();

  const handleEvaluate = async () => {
    setInlineError('');
    const trimmed = prompt.trim();
    if (!trimmed) {
      setInlineError('Please enter a prompt to evaluate.');
      return;
    }
    try {
      await evaluate(trimmed, category, targetModel);
    } catch (err) {
      setInlineError(err.message || 'Evaluation failed.');
    }
  };

  const handleClear = () => {
    setPrompt('');
    setInlineError('');
    clearEval();
  };

  const handleImprove = async () => {
    const trimmed = prompt.trim();
    if (!trimmed) {
      setInlineError('Please enter a prompt to improve.');
      return;
    }

    try {
      const mode = (useLocalAi && health.ollamaAvailable) ? 'ai' : 'rule';
      const evalId = evalResult ? evalResult.evaluation_id : null;
      const data = await improve({
        prompt: trimmed,
        category,
        target_model: targetModel,
        evaluation_id: evalId,
        mode,
      });

      navigate('/improve', { state: { improvementData: data, category, targetModel } });
    } catch (err) {
      setInlineError(err.message || 'Improvement failed.');
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      {/* Offline banner if server is unreachable */}
      {!health.online && !health.loading && (
        <div className="p-3.5 rounded-lg bg-surface border border-rose-200 text-rose-800 text-xs flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" strokeWidth={1.5} />
          <span>Cannot reach PromptIQ backend on port 8000. Verify the local server is running.</span>
        </div>
      )}

      {/* Main Prompt Editor */}
      <PromptEditor
        prompt={prompt}
        onChange={(val) => {
          setPrompt(val);
          if (inlineError) setInlineError('');
        }}
        onClear={handleClear}
        onEvaluate={handleEvaluate}
        onImprove={handleImprove}
        loading={evalLoading}
        improveLoading={improveLoading}
        error={inlineError}
        category={category}
        onCategoryChange={setCategory}
        targetModel={targetModel}
        onTargetModelChange={setTargetModel}
        score={evalResult?.overall_score}
      />

      {/* Evaluation Results Section */}
      {evalResult && (
        <section className="space-y-6 pt-6 border-t border-border max-w-3xl mx-auto" aria-live="polite">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-semibold text-primaryText tracking-tight">
                Evaluation breakdown
              </h2>
              <p className="text-xs text-secondaryText">
                Heuristic assessment across five structural dimensions
              </p>
            </div>

            {/* Improve action */}
            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5">
              {health.ollamaAvailable && (
                <label className="flex items-center gap-2 text-xs text-secondaryText bg-surface px-3 py-1.5 rounded-md border border-border cursor-pointer select-none hover:text-primaryText transition-colors">
                  <input
                    type="checkbox"
                    checked={useLocalAi}
                    onChange={(e) => setUseLocalAi(e.target.checked)}
                    className="rounded border-border text-primary focus:ring-accent"
                  />
                  <span>Local AI ({health.ollamaModel})</span>
                </label>
              )}

              <button
                type="button"
                onClick={handleImprove}
                disabled={improveLoading || evalLoading}
                className="h-9 px-4 rounded-md font-medium text-xs bg-surface border border-border text-primaryText hover:bg-elevated disabled:opacity-40 flex items-center justify-center gap-2 transition-colors"
              >
                {improveLoading ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" strokeWidth={1.5} />
                    <span>Improving...</span>
                  </>
                ) : (
                  <>
                    <Wand2 className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />
                    <span>Improve prompt</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Scores Overview: Gauge & Parameter Bars */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {/* Overall Gauge Card */}
            <div className="bg-surface rounded-xl border border-border p-5 flex flex-col items-center justify-center">
              <span className="text-xs text-secondaryText mb-3">
                Overall score
              </span>
              <ScoreGauge
                score={evalResult.overall_score}
                label={evalResult.label}
                size={144}
              />
            </div>

            {/* 5 Parameter Bars */}
            <div className="lg:col-span-2 bg-surface rounded-xl border border-border p-5 space-y-2.5">
              <span className="text-xs text-secondaryText block mb-1">
                Rubric dimensions
              </span>
              {['clarity', 'specificity', 'context', 'constraints', 'output_format'].map((param) => (
                <ParameterBar
                  key={param}
                  name={param}
                  score={evalResult.scores[param]?.score || 0}
                />
              ))}
            </div>
          </div>

          {/* Results: Strengths, Weaknesses, Suggestions & Detailed Breakdown */}
          <ResultList evaluation={evalResult} />
        </section>
      )}
    </div>
  );
}
