import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  ShieldCheck,
  Scale,
  GitCompare,
  Cpu,
  Layers,
  CheckCircle2,
} from 'lucide-react';

export default function Landing() {
  const features = [
    {
      title: 'Deterministic scoring',
      desc: 'Transparent heuristic evaluation across clarity, specificity, context, constraints, and output format.',
      icon: Scale,
    },
    {
      title: 'Conflict detection',
      desc: 'Automated detection of contradictory instructions including length, numeric bounds, tone, and formatting clashes.',
      icon: ShieldCheck,
    },
    {
      title: 'Intent-preserving rewrites',
      desc: 'Structural rewrites add explicit constraints and bracketed placeholders without hallucinating facts or names.',
      icon: Layers,
    },
    {
      title: 'Word-level diff comparison',
      desc: 'Inspect exact additions and removals side-by-side with dimensional score delta comparisons.',
      icon: GitCompare,
    },
    {
      title: 'Offline and local execution',
      desc: 'Zero mandatory external API calls. Runs locally with optional local Ollama integration for neural rewrites.',
      icon: Cpu,
    },
  ];

  return (
    <div className="space-y-16 py-8 sm:py-12 bg-background">
      {/* Hero Section */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center">
          {/* Left: Headline & Actions */}
          <div className="lg:col-span-7 space-y-5">
            <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight text-primaryText leading-tight">
              Deterministic prompt evaluation and structural linting
            </h1>

            <p className="text-sm sm:text-base text-secondaryText leading-relaxed max-w-xl">
              Inspect prompt clarity, specificity, context framing, and conflicting constraints offline with transparent heuristic rules.
            </p>

            <div className="pt-2 flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
              <Link
                to="/dashboard"
                className="h-10 px-5 rounded-md font-medium text-xs bg-primary text-white hover:bg-neutral-800 transition-colors flex items-center justify-center gap-2"
              >
                <span>Evaluate a prompt</span>
                <ArrowRight className="w-3.5 h-3.5" strokeWidth={1.75} />
              </Link>
              <Link
                to="/history"
                className="h-10 px-5 rounded-md font-medium text-xs bg-surface border border-border text-primaryText hover:bg-elevated transition-colors flex items-center justify-center"
              >
                Evaluation history
              </Link>
            </div>
          </div>

          {/* Right: Authentic Diagnostic Inspection Preview */}
          <div className="lg:col-span-5">
            <div className="bg-surface rounded-xl border border-border p-5 space-y-3.5 shadow-card">
              {/* Header */}
              <div className="flex items-center justify-between border-b border-border pb-3">
                <span className="text-xs font-mono text-secondaryText">diagnostic_run.json</span>
                <div className="flex items-center gap-2">
                  <span className="text-[11px] font-mono px-2 py-0.5 rounded-md bg-elevated border border-border text-secondaryText">
                    coding
                  </span>
                  <span className="text-[11px] font-mono font-medium px-2 py-0.5 rounded-md border border-border bg-elevated text-primaryText tabular-nums">
                    84/100
                  </span>
                </div>
              </div>

              {/* Sample Code Frame */}
              <div className="bg-elevated p-3 rounded-lg border border-border font-mono text-xs leading-relaxed space-y-1.5 text-primaryText">
                <p>
                  <span className="text-mutedText">role:</span> Senior database engineer
                </p>
                <p>
                  <span className="text-mutedText">task:</span> Optimize indexing for{' '}
                  <span className="bg-surface px-1 py-0.5 rounded border border-border">[table_name]</span>
                </p>
                <p>
                  <span className="text-mutedText">bounds:</span> &lt;200ms query latency, zero downtime
                </p>
              </div>

              {/* Metric Indicators */}
              <div className="space-y-2 pt-1 text-xs">
                <div className="space-y-1">
                  <div className="flex items-center justify-between text-secondaryText">
                    <span>Clarity and specificity</span>
                    <span className="font-mono tabular-nums text-primaryText">92/100</span>
                  </div>
                  <div className="w-full bg-elevated h-1.5 rounded-full overflow-hidden">
                    <div className="bg-emerald-600 h-full rounded-full" style={{ width: '92%' }} />
                  </div>
                </div>

                <div className="space-y-1">
                  <div className="flex items-center justify-between text-secondaryText">
                    <span>Constraints and limits</span>
                    <span className="font-mono tabular-nums text-primaryText">76/100</span>
                  </div>
                  <div className="w-full bg-elevated h-1.5 rounded-full overflow-hidden">
                    <div className="bg-amber-500 h-full rounded-full" style={{ width: '76%' }} />
                  </div>
                </div>
              </div>

              {/* Status Note */}
              <div className="flex items-center gap-2 pt-1 text-xs text-secondaryText">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" strokeWidth={1.75} />
                <span>Zero contradictory constraints detected</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Feature Cards Grid */}
      <section className="bg-surface py-12 border-t border-b border-border">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="mb-8">
            <h2 className="text-lg font-semibold text-primaryText tracking-tight">
              Engineered for precision and transparency
            </h2>
            <p className="text-xs text-secondaryText mt-0.5">
              Built on deterministic rule heuristics with zero black-box scoring
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {features.map((feat, idx) => {
              const Icon = feat.icon;
              return (
                <div
                  key={idx}
                  className="bg-background rounded-xl border border-border p-5 space-y-2"
                >
                  <div className="w-8 h-8 rounded-md bg-elevated border border-border flex items-center justify-center text-primaryText mb-2">
                    <Icon className="w-4 h-4 text-mutedText" strokeWidth={1.5} />
                  </div>
                  <h3 className="text-xs font-medium text-primaryText">{feat.title}</h3>
                  <p className="text-xs text-secondaryText leading-relaxed">{feat.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>
    </div>
  );
}
