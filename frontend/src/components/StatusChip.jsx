import React from 'react';
import { Server, Cpu } from 'lucide-react';

export default function StatusChip({ online, ollamaAvailable, ollamaModel }) {
  return (
    <div className="flex items-center gap-2 text-xs">
      {/* Backend Status */}
      <div
        className="flex items-center gap-1.5 px-2 py-1 rounded-md border border-border bg-elevated text-xs text-secondaryText"
        title={online ? 'Backend server running on port 8000' : "Can't reach the PromptIQ server"}
      >
        <span
          className={`w-1.5 h-1.5 rounded-full ${
            online ? 'bg-emerald-600' : 'bg-rose-500'
          }`}
        />
        <Server className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />
        <span className="font-mono text-[11px]">
          {online ? 'online' : 'offline'}
        </span>
      </div>

      {/* Local AI Status */}
      <div
        className="hidden sm:flex items-center gap-1.5 px-2 py-1 rounded-md border border-border bg-elevated text-xs text-secondaryText"
        title={ollamaAvailable ? `Local AI ready (${ollamaModel})` : 'Ollama not detected (optional)'}
      >
        <Cpu className="w-3.5 h-3.5 text-mutedText" strokeWidth={1.5} />
        <span className="font-mono text-[11px]">
          {ollamaAvailable ? 'local-ai' : 'rule-engine'}
        </span>
      </div>
    </div>
  );
}
