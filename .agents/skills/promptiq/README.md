# PromptIQ — Universal Cross-Platform AI Skill

PromptIQ is a portable, open-standard **Agent Skill** (`SKILL.md`) that analyzes, scores, detects contradictions in, and improves AI prompts before you send them to a model.

It preserves your exact intent, flags contradictory constraints instead of silently overriding them, inserts `[UPPERCASE_PLACEHOLDERS]` for missing context instead of inventing facts, and formats the improved prompt for your chosen **Target AI** (`Any AI`, `ChatGPT`, `Claude`, `Gemini`, `Reasoning o1/o3/R1`, or `Image AI`).

---

## Features & Capabilities

1. **5-Dimension Structural Evaluation (`0–100`):**
   - **Clarity (25%)**, **Specificity (20%)**, **Context (20%)**, **Constraints (15%)**, **Output Format (20%)**.
2. **Conflict Detection:** Flags contradictory length, numeric bounds, tone, audience level, format, or inclusion/exclusion rules.
3. **Intent-Preserving Prompt Improvement:** Rewrites structure around your original request verbatim, adding missing sections via `[UPPERCASE_PLACEHOLDERS]`.
4. **Target AI Adaptation:**
   - `claude` — Clean XML delimiters (`<role>`, `<task>`, `<context>`, `<constraints>`, `<output_format>`)
   - `chatgpt` — Markdown headings (`### Role`, `### Task`, `### Context`, `### Constraints`, `### Output Format`)
   - `gemini` — Context and reference inputs placed before the task
   - `reasoning` — Strips persona padding (`Act as...`) and chain-of-thought fluff in favor of crisp `Goal:` + `Constraints:` + schema
   - `image` — Visual descriptors (`Subject & scene`, `Style & medium`, `Lighting & composition`, `Avoid`) + aspect ratio
5. **Zero Paid APIs & Offline Ready:** Uses pure Python standard library (`./scripts/promptiq_cli.py`) when Python 3.10+ is available, or pure instruction-following via `./references/` in chat-only tools.

---

## Supported AI Platforms & Compatibility Matrix

| Platform | Install Location / Method | Manual Invocation | Auto Activation | Script Execution | Verification Status |
|---|---|---|---|---|---|
| **Google Antigravity** | `.agents/skills/promptiq/` or `~/.gemini/config/skills/promptiq/` | `/promptiq ...` | Yes | Yes | Verified locally |
| **Claude Code** | `.claude/skills/promptiq/` or `~/.claude/skills/promptiq/` | `/promptiq ...` | Yes | Yes | Format verified; live UI manual check |
| **Claude.ai Skills** | Upload `PromptIQ-skill.zip` via **Customize > Skills** | Mention skill / enable toggle | Yes | Plan-dependent | ZIP verified; web UI manual check |
| **OpenAI Codex** | `.agents/skills/promptiq/`, `.codex/skills/promptiq/`, or `~/.codex/skills/promptiq/` | `$promptiq` / `/promptiq` (version-dependent) | Yes | Yes | Format verified; live CLI manual check |
| **ChatGPT (Skills / Custom GPT)** | Skill upload (where available) or Custom GPT + `references/` files | Natural request in GPT/Project | Yes (in GPT/Skill) | Only with Code Interpreter | Files verified; web UI manual check |
| **Cursor** | `.cursor/skills/promptiq/`, `.agents/skills/promptiq/`, or `~/.cursor/skills/promptiq/` | `/promptiq` (where enabled) or mention | Yes | Yes | Format verified; IDE manual check |

Detailed platform-specific steps live in `./integrations/`:
- [Antigravity](./integrations/antigravity/README.md)
- [Claude Code](./integrations/claude-code/README.md)
- [Claude.ai](./integrations/claude-ai/README.md)
- [OpenAI Codex](./integrations/codex/README.md)
- [ChatGPT](./integrations/chatgpt/README.md)
- [Cursor](./integrations/cursor/README.md)

---

## Quick Installation

- **Agent / IDE tools (Antigravity, Claude Code, Codex, Cursor):**
  Copy the `promptiq/` folder into your platform's skills directory (for example, `.agents/skills/promptiq/`, `.claude/skills/promptiq/`, `.codex/skills/promptiq/`, or `.cursor/skills/promptiq/`), then start a new session.
- **Web Upload (Claude.ai Skills):**
  Upload `PromptIQ-skill.zip` under **Customize > Skills > Upload a skill**.
- **Standalone Python CLI (any terminal):**
  ```bash
  python ./scripts/promptiq_cli.py analyze "Write a blog post about healthy eating." --category content_writing --target-model claude
  python ./scripts/promptiq_cli.py improve "Write a blog post about healthy eating." --category content_writing --target-model claude
  ```

---

## Example Usage & Invocation Formats

*(Note: Slash-command prefixes such as `/promptiq`, `/promptiq analyze`, and `/promptiq improve` are example invocation formats and only work on platforms that support slash-skill commands. On chat platforms without slash commands, write a normal request mentioning PromptIQ or inside your Custom GPT / enabled Skill.)*

```text
/promptiq Write a blog post about healthy eating.
```

```text
/promptiq analyze target: reasoning | category: coding | Act as a senior engineer and think step-by-step to optimize this SQL query.
```

```text
/promptiq improve target: claude | category: coding | Create an async FastAPI endpoint for user login.
```

---

## Validation & Packaging

Run the bundled validation suite and rebuild the distribution ZIP:

```bash
python ./scripts/validate_skill.py
python ./scripts/package_skill.py
```

---

## Troubleshooting

- **Skill does not appear in `/` menu:** Ensure the folder is named `promptiq` (matching `name: promptiq` in [SKILL.md](./SKILL.md)), placed in the platform's exact skills directory, and start a fresh conversation.
- **Web platform cannot read `./references/`:** Upload `PromptIQ-skill.zip` (for Claude.ai) or attach the files inside `./references/` as Knowledge files (for Custom GPTs / Projects).
- **Script execution disabled in web chat:** PromptIQ falls back to following `./references/evaluation-rules.md`, `./references/prompt-analysis.md`, and `./references/prompt-improvement.md` directly.

## Known Limitations

- **LLM Estimation vs. Deterministic Python:** In environments where Python script execution (`./scripts/promptiq_cli.py`) is blocked, the AI estimates scores using the rubric in `./references/evaluation-rules.md` rather than running the exact deterministic Python regex engine.
- **English Calibration:** Heuristic rules are tuned for English prompts; non-English prompts receive an advisory notice.
- **Score Honesty:** Scores reflect structural completeness of how a prompt is written, not a guarantee of generative AI output quality.
- **Standalone Fallback Parity:** When `./scripts/promptiq_cli.py` is extracted outside the PromptIQ repository (without `backend/`), its embedded pure-stdlib fallback covers the core rubric and target formatting cleanly, while the full PromptIQ repository engine (`backend/app/evaluation/`) remains the richest reference implementation.
