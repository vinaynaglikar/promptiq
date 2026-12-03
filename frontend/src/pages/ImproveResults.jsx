import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import {
  ArrowLeft,
  Cpu,
  AlertTriangle,
  Download,
  Share2,
  Check,
} from 'lucide-react';
import DiffView from '../components/DiffView';
import ScoreComparison from '../components/ScoreComparison';
import CopyButton from '../components/CopyButton';

const TARGET_MODEL_LABELS = {
  general: 'Any AI',
  chatgpt: 'ChatGPT',
  claude: 'Claude',
  gemini: 'Gemini',
  reasoning: 'Reasoning',
  image: 'Image AI',
};

export default function ImproveResults() {
  const location = useLocation();
  const navigate = useNavigate();
  const improvementData = location.state?.improvementData;
  const category = location.state?.category || 'general';
  const targetModel = improvementData?.target_model || location.state?.targetModel || 'general';
  const targetModelLabel = TARGET_MODEL_LABELS[targetModel] || targetModel;

  const [activePrompt, setActivePrompt] = useState('');
  const [copiedReport, setCopiedReport] = useState(false);

  useEffect(() => {
    if (!improvementData) {
      navigate('/dashboard', { replace: true });
    } else {
      setActivePrompt(improvementData.improved_prompt);
    }
  }, [improvementData, navigate]);

  if (!improvementData) {
    return null;
  }

  const {
    original_prompt,
    improved_prompt,
    changes,
    placeholders,
    placeholder_guides,
    clarification,
    diff,
    original_evaluation,
    improved_evaluation,
    mode_requested,
    mode_used,
    model,
    fallback_reason,
    disclaimer,
  } = improvementData;

  const origScore = original_evaluation.overall_score;
  const imprScore = improved_evaluation.overall_score;

  let modeBannerText = 'Improved with: Rule-based engine';
  let isFallback = false;
  if (mode_used === 'ai') {
    modeBannerText = `Improved with: Local AI (${model || 'llama3.2:3b'})`;
  } else if (mode_requested === 'ai' && fallback_reason) {
    isFallback = true;
    modeBannerText = `Local AI was unavailable (${fallback_reason}), so the rule-based engine was used.`;
  }
  if (targetModel && targetModel !== 'general') {
    modeBannerText = `${modeBannerText} · Target: ${targetModelLabel}`;
  }

  const generateMarkdownReport = () => {
    const timestamp = new Date().toLocaleString();
    const formattedChanges = (changes || [])
      .map((c, i) => {
        const desc = typeof c === 'string' ? c : c.description || c.type || '';
        return `${i + 1}. ${desc}`;
      })
      .join('\n');

    const placeholderSection = (placeholder_guides && placeholder_guides.length > 0)
      ? `\n## Placeholder Guide\n${placeholder_guides.map((g) => `- \`${g.placeholder}\`: ${g.description}`).join('\n')}`
      : '';

    const clarificationSection = clarification?.questions?.length
      ? `\n## Clarification Questions\n${clarification.questions.map((q, i) => `${i + 1}. ${q}`).join('\n')}`
      : clarification?.assumptions?.length
      ? `\n## Explicit Assumptions\n${clarification.assumptions.map((a) => `- ${a}`).join('\n')}`
      : '';

    return `# PromptIQ Evaluation Report
Generated: ${timestamp}
Category: ${category}
Target AI: ${targetModelLabel}
Mode: ${mode_used} ${model ? `(${model})` : ''}

## Score Summary
- Original Prompt: ${origScore}/100 (${original_evaluation.label})
- Improved Prompt: ${imprScore}/100 (${improved_evaluation.label})
- Delta: ${imprScore >= origScore ? `+${imprScore - origScore}` : `${imprScore - origScore}`} points
${original_evaluation.clarity_assessment ? `\n## Clarity Assessment\n${original_evaluation.clarity_assessment}\n` : ''}${clarificationSection}
## Original Prompt
\`\`\`
${original_prompt}
\`\`\`

## Improved Prompt
\`\`\`
${activePrompt || improved_prompt}
\`\`\`
${placeholderSection}
## Applied Structural Changes
${formattedChanges || 'None'}

## Structural Parameter Breakdown
| Parameter | Original | Improved |
|---|---|---|
| Clarity (25%) | ${original_evaluation.scores?.clarity?.score || 0}/100 | ${improved_evaluation.scores?.clarity?.score || 0}/100 |
| Specificity (20%) | ${original_evaluation.scores?.specificity?.score || 0}/100 | ${improved_evaluation.scores?.specificity?.score || 0}/100 |
| Context (20%) | ${original_evaluation.scores?.context?.score || 0}/100 | ${improved_evaluation.scores?.context?.score || 0}/100 |
| Constraints (15%) | ${original_evaluation.scores?.constraints?.score || 0}/100 | ${improved_evaluation.scores?.constraints?.score || 0}/100 |
| Output Format (20%) | ${original_evaluation.scores?.output_format?.score || 0}/100 | ${improved_evaluation.scores?.output_format?.score || 0}/100 |
`;
  };

  const handleCopyReport = () => {
    navigator.clipboard.writeText(generateMarkdownReport());
    setCopiedReport(true);
    setTimeout(() => setCopiedReport(false), 2000);
  };

  const handleDownloadReport = () => {
    const report = generateMarkdownReport();
    const blob = new Blob([report], { type: 'text/markdown;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `promptiq-report-${Date.now()}.md`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const delta = imprScore - origScore;

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      {/* Top Navigation */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-border pb-4">
        <Link
          to="/dashboard"
          className="inline-flex items-center gap-1.5 text-xs text-secondaryText hover:text-primaryText transition-colors"
        >
          <ArrowLeft className="w-3.5 h-3.5" strokeWidth={1.5} />
          <span>Back to dashboard</span>
        </Link>

        <div className="flex items-center gap-2">
          <CopyButton text={activePrompt || improved_prompt} />

          <button
            type="button"
            onClick={handleCopyReport}
            className="h-8 px-3 rounded-md bg-surface border border-border text-xs text-secondaryText hover:text-primaryText transition-colors flex items-center gap-1.5"
          >
            {copiedReport ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Share2 className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />}
            <span>{copiedReport ? 'Copied' : 'Share report'}</span>
          </button>

          <button
            type="button"
            onClick={handleDownloadReport}
            className="h-8 px-3 rounded-md bg-surface border border-border text-xs text-secondaryText hover:text-primaryText transition-colors flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />
            <span>Export MD</span>
          </button>
        </div>
      </div>

      {/* Engine Mode Banner */}
      <div className={`p-3 rounded-lg border text-xs flex items-center gap-2.5 ${
        isFallback
          ? 'bg-amber-50/70 border-amber-200 text-amber-900'
          : 'bg-surface border-border text-secondaryText'
      }`}>
        {isFallback ? (
          <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" strokeWidth={1.5} />
        ) : (
          <Cpu className="w-4 h-4 text-mutedText shrink-0" strokeWidth={1.5} />
        )}
        <span>{modeBannerText}</span>
      </div>

      {/* Score Delta Summary Card */}
      <div className="p-4 rounded-xl bg-surface border border-border flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-sm font-semibold text-primaryText">
            Improvement analysis
          </h2>
          <p className="text-xs text-secondaryText mt-0.5">
            {delta > 0
              ? `Score improved by +${delta} points vs original prompt`
              : delta === 0
              ? 'Structural score remains optimal'
              : `Score delta: ${delta} points`}
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="text-right">
            <span className="text-[11px] text-mutedText block">Original</span>
            <span className="font-mono text-sm tabular-nums text-secondaryText">{origScore}/100</span>
          </div>
          <span className="text-mutedText">→</span>
          <div className="text-left">
            <span className="text-[11px] text-mutedText block">Improved</span>
            <span className="font-mono text-sm tabular-nums text-primaryText font-semibold">{imprScore}/100</span>
          </div>
        </div>
      </div>

      {/* Diff View */}
      <DiffView
        diff={diff}
        improvedPrompt={improved_prompt}
        changes={changes}
        placeholders={placeholders}
        placeholderGuides={placeholder_guides}
        onPromptChange={setActivePrompt}
      />

      {/* Clarification, Recommendations & Placeholder Guide */}
      {(
        clarification?.questions?.length > 0 ||
        clarification?.recommended_features?.length > 0 ||
        clarification?.assumptions?.length > 0 ||
        placeholder_guides?.length > 0
      ) && (
        <div className="bg-surface rounded-xl border border-border p-5 space-y-4">
          {clarification?.questions?.length > 0 && (
            <div className="space-y-2">
              <h3 className="text-xs font-semibold text-primaryText">Clarification questions</h3>
              <ol className="space-y-1.5 text-xs text-secondaryText pl-4 list-decimal">
                {clarification.questions.map((q, idx) => (
                  <li key={idx} className="leading-relaxed text-primaryText">{q}</li>
                ))}
              </ol>
            </div>
          )}

          {clarification?.recommended_features?.length > 0 && (
            <div className="space-y-2">
              <h3 className="text-xs font-semibold text-primaryText">Context-aware recommended features</h3>
              <ul className="space-y-1.5 text-xs text-secondaryText">
                {clarification.recommended_features.map((f, idx) => (
                  <li key={idx} className="flex items-start gap-2">
                    <span className="text-mutedText">•</span>
                    <span className="leading-relaxed">{f}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {clarification?.assumptions?.length > 0 && (
            <div className="space-y-2">
              <h3 className="text-xs font-semibold text-primaryText">Explicit assumptions</h3>
              <ul className="space-y-1.5 text-xs text-secondaryText">
                {clarification.assumptions.map((a, idx) => (
                  <li key={idx} className="flex items-start gap-2">
                    <span className="text-mutedText">•</span>
                    <span className="leading-relaxed">{a}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {placeholder_guides && placeholder_guides.length > 0 && (
            <div className="space-y-2">
              <h3 className="text-xs font-semibold text-primaryText">Placeholder requirements</h3>
              <ul className="space-y-2 text-xs text-secondaryText">
                {placeholder_guides.map((g, idx) => (
                  <li key={idx} className="space-y-0.5">
                    <span className="font-mono text-[11px] bg-elevated px-1.5 py-0.5 rounded border border-border text-primaryText">
                      {g.placeholder}
                    </span>
                    <p className="text-xs text-secondaryText leading-relaxed pl-0.5">
                      {g.description}
                      {g.example ? ` (e.g., ${g.example})` : ''}
                    </p>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Score Comparison */}
      <ScoreComparison
        originalEval={original_evaluation}
        improvedEval={improved_evaluation}
      />

      {/* Structural Changes List */}
      {changes && changes.length > 0 && (
        <div className="bg-surface rounded-xl border border-border p-5 space-y-3">
          <h3 className="text-xs font-semibold text-primaryText">Applied structural modifications</h3>
          <ul className="space-y-2 text-xs text-secondaryText">
            {changes.map((change, idx) => {
              const text = typeof change === 'string'
                ? change
                : change?.description || change?.type || JSON.stringify(change);
              const type = typeof change === 'object' && change?.type ? change.type.replace(/_/g, ' ') : null;
              return (
                <li key={idx} className="flex items-start gap-2">
                  <span className="text-mutedText font-mono text-xs">{idx + 1}.</span>
                  <div className="leading-relaxed text-primaryText">
                    {type && (
                      <span className="text-[11px] font-mono text-mutedText uppercase tracking-wider mr-2 bg-elevated px-1.5 py-0.5 rounded border border-border">
                        {type}
                      </span>
                    )}
                    <span>{text}</span>
                  </div>
                </li>
              );
            })}
          </ul>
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
