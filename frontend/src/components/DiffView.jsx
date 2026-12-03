import React, { useState, useMemo } from 'react';
import { GitCompare, Eye, Edit3, RotateCcw } from 'lucide-react';
import CopyButton from './CopyButton';

export default function DiffView({ diff, improvedPrompt, changes, placeholders, placeholderGuides = [], onPromptChange }) {
  const [showChanges, setShowChanges] = useState(true);
  const [placeholderValues, setPlaceholderValues] = useState({});
  const [interactiveMode, setInteractiveMode] = useState(false);

  const guideMap = useMemo(() => {
    const map = {};
    (placeholderGuides || []).forEach((g) => {
      if (g?.placeholder) map[g.placeholder] = g;
    });
    return map;
  }, [placeholderGuides]);

  const customizedPrompt = useMemo(() => {
    if (!improvedPrompt) return '';
    let text = improvedPrompt;
    Object.entries(placeholderValues).forEach(([ph, val]) => {
      if (val && val.trim()) {
        text = text.replaceAll(ph, val.trim());
      }
    });
    return text;
  }, [improvedPrompt, placeholderValues]);

  const handlePlaceholderInput = (ph, val) => {
    const updated = { ...placeholderValues, [ph]: val };
    setPlaceholderValues(updated);
    if (onPromptChange) {
      let text = improvedPrompt;
      Object.entries(updated).forEach(([k, v]) => {
        if (v && v.trim()) text = text.replaceAll(k, v.trim());
      });
      onPromptChange(text);
    }
  };

  const handleResetPlaceholders = () => {
    setPlaceholderValues({});
    if (onPromptChange) onPromptChange(improvedPrompt);
  };

  return (
    <div className="space-y-3">
      {/* Diff box header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <GitCompare className="w-4 h-4 text-mutedText" strokeWidth={1.5} />
          <span className="text-xs font-semibold text-primaryText">Improved prompt</span>
        </div>
        <div className="flex items-center gap-2">
          {placeholders && placeholders.length > 0 && (
            <button
              type="button"
              onClick={() => setInteractiveMode(!interactiveMode)}
              className={`text-xs h-7 px-2.5 rounded-md border flex items-center gap-1.5 transition-colors ${
                interactiveMode
                  ? 'bg-primary text-white border-primary'
                  : 'bg-surface border-border text-secondaryText hover:text-primaryText'
              }`}
            >
              <Edit3 className="w-3 h-3" strokeWidth={1.5} />
              <span>{interactiveMode ? 'Done filling' : 'Fill placeholders'}</span>
            </button>
          )}

          <button
            type="button"
            onClick={() => setShowChanges(!showChanges)}
            className="text-xs h-7 px-2.5 rounded-md bg-surface border border-border text-secondaryText hover:text-primaryText hover:bg-elevated flex items-center gap-1.5 transition-colors"
          >
            <Eye className="w-3 h-3" strokeWidth={1.5} />
            <span>{showChanges ? 'Hide diff' : 'Show changes'}</span>
          </button>

          <CopyButton text={customizedPrompt || improvedPrompt} />
        </div>
      </div>

      {/* Interactive Placeholder Filling Panel */}
      {interactiveMode && placeholders && placeholders.length > 0 && (
        <div className="p-4 rounded-xl bg-surface border border-border space-y-2.5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-primaryText">
              Fill placeholders
            </span>
            {Object.keys(placeholderValues).length > 0 && (
              <button
                type="button"
                onClick={handleResetPlaceholders}
                className="text-[11px] text-mutedText hover:text-rose-600 flex items-center gap-1 transition-colors"
              >
                <RotateCcw className="w-3 h-3" strokeWidth={1.5} />
                <span>Reset</span>
              </button>
            )}
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {placeholders.map((ph, idx) => {
              const guide = guideMap[ph];
              return (
                <div key={idx} className="space-y-1">
                  <label className="text-[11px] font-mono text-mutedText block truncate">
                    {ph}
                  </label>
                  {guide?.description && (
                    <p className="text-[11px] text-secondaryText leading-snug">
                      {guide.description}
                    </p>
                  )}
                  <input
                    type="text"
                    value={placeholderValues[ph] || ''}
                    onChange={(e) => handlePlaceholderInput(ph, e.target.value)}
                    placeholder={guide?.example ? `e.g., ${guide.example}` : `Value for ${ph}...`}
                    className="w-full px-2.5 py-1 text-xs rounded-md border border-border bg-elevated text-primaryText focus:border-neutral-400 focus:outline-none"
                  />
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Prompt Body */}
      <div className="p-4 rounded-xl bg-surface border border-border font-mono text-xs leading-relaxed text-primaryText space-y-2 whitespace-pre-wrap">
        {showChanges && diff && Array.isArray(diff) ? (
          <div>
            {diff.map((part, index) => {
              const isAdded = part.type === 'added' || part.added;
              const isRemoved = part.type === 'removed' || part.removed;
              const text = part.text ?? part.value ?? '';

              if (isAdded) {
                return (
                  <span
                    key={index}
                    className="bg-emerald-50 text-emerald-800 border-b border-emerald-300 font-medium px-0.5 rounded-xs"
                  >
                    {text}
                  </span>
                );
              }
              if (isRemoved) {
                return (
                  <span
                    key={index}
                    className="bg-rose-50 text-rose-800 line-through px-0.5 rounded-xs opacity-75"
                  >
                    {text}
                  </span>
                );
              }
              return <span key={index}>{text}</span>;
            })}
          </div>
        ) : (
          <div>{customizedPrompt || improvedPrompt}</div>
        )}
      </div>
    </div>
  );
}
