---
name: promptiq
description: >-
  Evaluates, scores, detects structural conflicts in, and improves prompts
  tailored to a chosen target AI model (Any AI, ChatGPT, Claude, Gemini,
  Reasoning o1/o3/R1, or Image AI) using PromptIQ's transparent 5-dimension
  rubric and intent-preserving rewrite rules. Use when the user asks to
  analyze, evaluate, score, debug, or improve a prompt, or invokes /promptiq.
license: MIT
compatibility: >-
  Works on any Agent Skills compatible environment (Antigravity, Claude Code,
  Claude.ai Skills, OpenAI Codex, ChatGPT Skills, Cursor). Optional offline CLI
  requires Python 3.10+ with standard library only.
metadata:
  author: vinaynaglikar
  version: "1.0.0"
  homepage: https://github.com/vinaynaglikar/promptiq
---

# PromptIQ Universal Skill

PromptIQ evaluates, diagnoses, and improves prompts before they are sent to an AI tool. It scores **prompt structure** transparently, preserves the user's exact intent, flags contradictory instructions instead of silently overriding them, and adapts output formatting to the chosen **Target AI**.

## Core Principles

1. **Honesty:** Scores are heuristic estimates of *prompt structure*, not objective measurements of AI response quality. State this clearly whenever reporting scores.
2. **Intent Preservation:** Never remove, contradict, or replace the user's core goal, and never invent facts, names, numbers, or constraints. Place missing information in `[UPPERCASE_PLACEHOLDERS]`.
3. **Visible Conflict Detection:** Detect contradictory constraints (e.g., *short* vs. *detailed*, *formal* vs. *casual*, conflicting word limits) and report them visibly rather than auto-resolving them.
4. **Target-Aware Formatting:** Adapt structural layout—never the user's intent—to the destination AI model.

## Invocation Formats

Users may invoke PromptIQ naturally or via slash-command style where supported by the host platform:

- `/promptiq <prompt>` — Evaluate and improve using inferred category and `general` (`Any AI`) target.
- `/promptiq analyze <prompt>` — Evaluate, score, and return diagnostics without rewriting.
- `/promptiq improve <prompt>` — Evaluate and produce an intent-preserved rewrite with rationale and placeholders.
- Natural requests (automatic activation), e.g., *"Evaluate this prompt for Claude"* or *"Improve my prompt for a reasoning model"*.

*(Note: Slash commands like `/promptiq` depend on the host platform's command parser; see platform guides in `./integrations/`.)*

## Inputs & Defaults

Identify from the user's request (or infer / apply defaults):
- **Prompt:** Required text (1–5000 characters).
- **Action:** `both` (default), `analyze`, or `improve`.
- **Category:** `general` | `coding` | `content_writing` | `education` | `research` | `image_generation`.
- **Target AI:** `general` (`Any AI`, default) | `chatgpt` | `claude` | `gemini` | `reasoning` (`o1/o3/R1`) | `image` (`Midjourney/Flux/DALL-E`).

## Prompt Analysis & Evaluation Workflow

When Python is available in an agent/IDE environment, prefer running the bundled offline script for exact deterministic scoring:

```bash
python ./scripts/promptiq_cli.py analyze "<prompt>" --category <category> --target-model <target_model> --json
```

If script execution is unavailable (e.g., web chat environments), apply the exact methodology directly:

1. **Follow [./references/prompt-analysis.md](./references/prompt-analysis.md)** to parse directives, detect unclear or vague wording, spot dangling pronoun references (`it`, `this`, `that`), identify missing context/constraints/output-format, and check for conflicts.
2. **Score across the 5 weighted dimensions in [./references/evaluation-rules.md](./references/evaluation-rules.md):**
   - **Clarity (25%)**, **Specificity (20%)**, **Context (20%)**, **Constraints (15%)**, **Output Format (20%)**.
   - Compute `overall_score = round_half_up(sum(score_i * weight_i))` clamped `0–100`: `0–29` Weak, `30–49` Needs Work, `50–69` Fair, `70–84` Good, `85–100` Excellent.
3. **Add Target AI Notices** from [./references/evaluation-rules.md](./references/evaluation-rules.md) (e.g., recommending XML tags for `claude`, Markdown headings for `chatgpt`, or removing persona/step-by-step padding for `reasoning`).

## Prompt Improvement Workflow

When Python is available, run:

```bash
python ./scripts/promptiq_cli.py improve "<prompt>" --category <category> --target-model <target_model> --json
```

Otherwise, apply **[./references/prompt-improvement.md](./references/prompt-improvement.md)**:

1. Normalize the user's prompt text (trim, collapse whitespace, capitalize first letter, ensure terminal punctuation) while preserving their exact request verbatim.
2. Insert missing Role, Input, Context, Audience, Constraints, and Output Format elements using `[UPPERCASE_PLACEHOLDERS]` and safe category defaults.
3. Never invent facts or resolve conflicts silently; report every detected conflict in the change summary.
4. Format the improved prompt for the chosen **Target AI** (`general`, `chatgpt`, `claude`, `gemini`, `reasoning`, or `image`).
5. Re-evaluate the improved prompt with `[PLACEHOLDERS]` stripped so placeholders earn zero unearned points.

## Output Format

Keep responses concise, structured, and copy-ready:

1. **Summary Header:** Overall Score (`X/100 · Label`), Category, Target AI, and a compact 5-dimension breakdown table.
2. **Diagnostics:**
   - **Conflicts:** List any detected contradictions with evidence (omit section if none).
   - **Target AI Notices:** Platform/model-specific advice (omit if none).
   - **Strengths & Weaknesses:** Key matched and missed signals.
   - **Actionable Recommendations:** Top 2–5 concrete fixes.
3. **Improved Prompt** *(for `improve` or `both`)*: Placed inside a single fenced code block.
4. **Why Improvements Were Made & Placeholders:** Brief bullet list explaining structural additions and every `[UPPERCASE_PLACEHOLDER]` the user should fill in.
5. **Disclaimer:** State clearly that scores reflect prompt structural completeness, not guaranteed AI output quality.

## Examples

**Example 1 — Analyze (`reasoning`, `coding`):**
User: `/promptiq analyze target: reasoning | category: coding | Act as a senior engineer and think step-by-step to optimize this SQL query.`
Result: Reports the 5-dimension scores, flags a Target AI notice advising against persona padding and explicit `"think step-by-step"` instructions for reasoning models, flags missing input SQL and output schema, and lists top actionable fixes.

**Example 2 — Improve (`claude`, `content_writing`):**
User: `/promptiq improve target: claude | Write a blog post about healthy eating.`
Result: Scores original prompt (`25/100 · Weak`), preserves `"Write a blog post about healthy eating."` inside `<task>`, wraps suggested `<role>`, `<context>`, `<constraints>`, and `<output_format>` in clean XML tags with `[WHO_YOU_ARE_AND_WHY_YOU_NEED_THIS]`, `[TARGET_AUDIENCE]`, `[TONE]`, and `[WORD_COUNT]`, and explains every addition.

## Error Handling

- **Empty or whitespace-only prompt:** Ask the user to provide prompt text (1–5000 characters) before evaluating.
- **Prompt over 5000 characters:** Inform the user of the 5000-character limit and ask them to trim or summarize attached sample material.
- **Non-English prompt:** Proceed with analysis/improvement, and include a notice that scoring heuristics are calibrated for English syntax.
- **Unknown category or target model:** Fall back to `general` and note the fallback transparently.
- **Script unavailable or fails:** Fall back cleanly to applying the rules in `./references/` directly without interrupting the user.
