import React, { useState, useMemo, useRef, useEffect } from 'react';
import { Eraser, Loader2, ChevronDown, Check, Wand2, Cpu } from 'lucide-react';

const CATEGORIES = [
  { value: 'coding', label: 'Coding' },
  { value: 'general', label: 'General' },
  { value: 'content_writing', label: 'Writing' },
  { value: 'education', label: 'Education' },
  { value: 'research', label: 'Research' },
  { value: 'image_generation', label: 'Image prompt' },
];

const TARGET_MODELS = [
  { value: 'general', label: 'Any AI' },
  { value: 'chatgpt', label: 'ChatGPT' },
  { value: 'claude', label: 'Claude' },
  { value: 'gemini', label: 'Gemini' },
  { value: 'reasoning', label: 'Reasoning' },
  { value: 'image', label: 'Image AI' },
];

const SAMPLE_PROMPTS = [
  {
    title: 'Student records',
    category: 'coding',
    text: 'Create a Java program to manage student records including ID, name, GPA, and graduation status. Include methods for adding, updating, and displaying records.',
  },
  {
    title: 'FastAPI endpoint',
    category: 'coding',
    text: 'Write an asynchronous FastAPI endpoint for user registration with Pydantic validation, bcrypt hashing, and SQLite database persistence.',
  },
  {
    title: 'SQL indexing',
    category: 'content_writing',
    text: 'Write a comprehensive technical guide explaining B-Tree indexing in PostgreSQL for junior developers, complete with SQL EXPLAIN ANALYZE examples.',
  },
  {
    title: 'Calculus tutor',
    category: 'education',
    text: 'Act as a patient mathematics tutor. Explain derivatives to a beginner using the real-world analogy of a speedometer in a car, followed by 2 practice questions.',
  },
];

export default function PromptEditor({
  prompt,
  onChange,
  onClear,
  onEvaluate,
  onImprove,
  loading,
  improveLoading,
  error,
  category = 'coding',
  onCategoryChange,
  targetModel = 'general',
  onTargetModelChange,
  score = null,
}) {
  const [openMenu, setOpenMenu] = useState(null);
  const menusRef = useRef(null);
  const maxLen = 5000;
  const currentLen = prompt ? prompt.length : 0;

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (menusRef.current && !menusRef.current.contains(e.target)) {
        setOpenMenu(null);
      }
    };
    const handleEscape = (e) => {
      if (e.key === 'Escape') setOpenMenu(null);
    };
    document.addEventListener('mousedown', handleClickOutside);
    document.addEventListener('keydown', handleEscape);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.removeEventListener('keydown', handleEscape);
    };
  }, []);

  // Live dynamic telemetry metrics
  const telemetry = useMemo(() => {
    if (!prompt || !prompt.trim()) {
      return { words: 0, tokens: 0, readSec: 0, status: 'empty' };
    }
    const words = prompt.trim().split(/\s+/).filter(Boolean).length;
    const tokens = Math.ceil(words * 1.3);
    const readSec = Math.max(1, Math.round((words / 200) * 60));
    let status = 'short';
    if (words >= 40) status = 'detailed';
    else if (words >= 15) status = 'moderate';
    return { words, tokens, readSec, status };
  }, [prompt]);

  const handleKeyDown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      if (!loading && !improveLoading) {
        onEvaluate();
      }
    }
  };

  const handleSelectSample = (sample) => {
    onChange(sample.text);
    if (onCategoryChange) {
      onCategoryChange(sample.category);
    }
  };

  const currentCatObj = CATEGORIES.find((c) => c.value === category) || { label: 'Coding' };
  const currentModelObj = TARGET_MODELS.find((m) => m.value === targetModel) || { label: 'Any AI' };

  return (
    <div className="bg-surface rounded-xl border border-border p-6 max-w-3xl mx-auto space-y-4">
      {/* Context header */}
      <div className="flex flex-col sm:flex-row sm:items-baseline justify-between gap-2 border-b border-border pb-4">
        <div>
          <h1 className="text-lg font-semibold text-primaryText tracking-tight">
            Prompt evaluation & improvement
          </h1>
          <p className="text-xs text-secondaryText mt-0.5">
            Deterministic structural heuristics across five core dimensions
          </p>
        </div>

        {/* Score indicator, target AI model & category dropdowns */}
        <div ref={menusRef} className="flex items-center gap-2 self-start sm:self-auto">
          {score !== null && score !== undefined && (
            <span className="px-2 py-0.5 rounded-md text-xs font-mono tabular-nums font-medium bg-elevated border border-border text-secondaryText">
              Score: <span className="text-primaryText font-semibold">{score}</span>/100
            </span>
          )}

          <div className="relative">
            <button
              type="button"
              aria-label="Target AI model"
              aria-expanded={openMenu === 'model'}
              onClick={() => onTargetModelChange && setOpenMenu(openMenu === 'model' ? null : 'model')}
              className="px-2.5 py-1 rounded-md text-xs font-medium bg-elevated border border-border text-secondaryText hover:text-primaryText transition-colors flex items-center gap-1.5"
            >
              <Cpu className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />
              <span>{currentModelObj.label}</span>
              {onTargetModelChange && (
                <ChevronDown className={`w-3.5 h-3.5 text-mutedText transition-transform ${openMenu === 'model' ? 'rotate-180' : ''}`} strokeWidth={1.5} />
              )}
            </button>

            {openMenu === 'model' && onTargetModelChange && (
              <div className="absolute right-0 top-full mt-1 w-40 bg-surface border border-border rounded-md shadow-card z-20 py-1 overflow-hidden">
                <div className="px-2.5 py-1 text-[11px] text-mutedText border-b border-border mb-1">
                  Target AI
                </div>
                {TARGET_MODELS.map((m) => (
                  <button
                    key={m.value}
                    type="button"
                    onClick={() => {
                      onTargetModelChange(m.value);
                      setOpenMenu(null);
                    }}
                    className={`w-full px-2.5 py-1 text-xs text-left flex items-center justify-between transition-colors ${targetModel === m.value
                        ? 'bg-elevated text-primaryText font-medium'
                        : 'text-secondaryText hover:bg-elevated hover:text-primaryText'
                      }`}
                  >
                    <span>{m.label}</span>
                    {targetModel === m.value && <Check className="w-3.5 h-3.5 text-primaryText" strokeWidth={1.75} />}
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className="relative">
            <button
              type="button"
              aria-label="Prompt category"
              aria-expanded={openMenu === 'category'}
              onClick={() => onCategoryChange && setOpenMenu(openMenu === 'category' ? null : 'category')}
              className="px-2.5 py-1 rounded-md text-xs font-medium bg-elevated border border-border text-secondaryText hover:text-primaryText transition-colors flex items-center gap-1.5"
            >
              <span>{currentCatObj.label}</span>
              {onCategoryChange && (
                <ChevronDown className={`w-3.5 h-3.5 text-mutedText transition-transform ${openMenu === 'category' ? 'rotate-180' : ''}`} strokeWidth={1.5} />
              )}
            </button>

            {openMenu === 'category' && onCategoryChange && (
              <div className="absolute right-0 top-full mt-1 w-36 bg-surface border border-border rounded-md shadow-card z-20 py-1 overflow-hidden">
                <div className="px-2.5 py-1 text-[11px] text-mutedText border-b border-border mb-1">
                  Category
                </div>
                {CATEGORIES.map((cat) => (
                  <button
                    key={cat.value}
                    type="button"
                    onClick={() => {
                      onCategoryChange(cat.value);
                      setOpenMenu(null);
                    }}
                    className={`w-full px-2.5 py-1 text-xs text-left flex items-center justify-between transition-colors ${category === cat.value
                        ? 'bg-elevated text-primaryText font-medium'
                        : 'text-secondaryText hover:bg-elevated hover:text-primaryText'
                      }`}
                  >
                    <span>{cat.label}</span>
                    {category === cat.value && <Check className="w-3.5 h-3.5 text-primaryText" strokeWidth={1.75} />}
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Sample prompts */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-1 text-xs">
        <span className="text-xs text-mutedText shrink-0 mr-1">
          Samples:
        </span>
        {SAMPLE_PROMPTS.map((sample, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => handleSelectSample(sample)}
            className="px-2 py-0.5 rounded-md bg-elevated text-secondaryText hover:text-primaryText hover:bg-neutral-200/60 text-xs transition-colors shrink-0 border border-border"
          >
            {sample.title}
          </button>
        ))}
      </div>

      {/* Textarea container */}
      <div className="bg-surface rounded-lg p-3.5 border border-border focus-within:border-neutral-400 transition-colors space-y-2">
        <div className="flex items-center justify-between text-xs">
          <label htmlFor="prompt-input" className="text-xs font-medium text-primaryText">
            Prompt input
          </label>
          <div className="flex items-center gap-3">
            {prompt && (
              <button
                type="button"
                onClick={onClear}
                disabled={loading || improveLoading}
                className="text-xs text-mutedText hover:text-rose-600 flex items-center gap-1 transition-colors"
              >
                <Eraser className="w-3 h-3" strokeWidth={1.5} />
                <span>Clear</span>
              </button>
            )}
            <span className="text-xs font-mono tabular-nums text-mutedText">
              {currentLen}/{maxLen}
            </span>
          </div>
        </div>

        <textarea
          id="prompt-input"
          value={prompt}
          onChange={(e) => {
            if (e.target.value.length <= maxLen) {
              onChange(e.target.value);
            }
          }}
          onKeyDown={handleKeyDown}
          placeholder="Enter a prompt to inspect clarity, context, constraints, and conflicts..."
          rows={4}
          maxLength={maxLen}
          className="w-full bg-transparent border-0 p-0 text-xs sm:text-sm text-primaryText placeholder:text-placeholder focus:ring-0 focus:outline-none resize-y min-h-[96px] leading-relaxed"
        />

        {/* Telemetry bar */}
        <div className="pt-2 border-t border-border flex items-center justify-between text-xs font-mono tabular-nums text-mutedText">
          <div className="flex items-center gap-4">
            <span>{telemetry.words} words</span>
            <span>~{telemetry.tokens} tokens</span>
            <span className="hidden sm:inline">{telemetry.readSec}s read</span>
          </div>

          <div className="flex items-center gap-1.5">
            <span className="text-mutedText">density:</span>
            <span className="text-secondaryText font-medium">{telemetry.status}</span>
          </div>
        </div>
      </div>

      {error && (
        <p className="text-xs text-rose-600 flex items-center gap-1.5" role="alert">
          <span className="w-1.5 h-1.5 rounded-full bg-rose-600" />
          <span>{error}</span>
        </p>
      )}

      {/* Action buttons */}
      <div className="pt-1 flex flex-col sm:flex-row items-center gap-2.5">
        <button
          type="button"
          onClick={onEvaluate}
          disabled={loading || improveLoading}
          className="w-full sm:flex-1 h-10 px-4 rounded-md bg-primary text-white text-xs font-medium hover:bg-neutral-800 active:bg-neutral-800 disabled:opacity-40 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" strokeWidth={1.75} />
              <span>Evaluating...</span>
            </>
          ) : (
            <>
              <span>Evaluate prompt</span>
              <kbd className="hidden sm:inline font-mono text-[10px] bg-neutral-800 text-neutral-300 px-1.5 py-0.5 rounded">
                Ctrl+Enter
              </kbd>
            </>
          )}
        </button>

        {onImprove && (
          <button
            type="button"
            onClick={onImprove}
            disabled={loading || improveLoading}
            className="w-full sm:w-auto h-10 px-4 rounded-md border border-border bg-surface text-primaryText hover:bg-elevated active:bg-elevated disabled:opacity-40 disabled:cursor-not-allowed text-xs font-medium transition-colors flex items-center justify-center gap-2"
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
        )}
      </div>
    </div>
  );
}
