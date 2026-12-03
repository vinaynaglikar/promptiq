---
name: promptiq
description: >-
  Evaluates, scores, detects structural conflicts in, and improves prompts
  tailored to a chosen target AI model (Any AI, ChatGPT, Claude, Gemini,
  Reasoning o1/o3/R1, or Image AI) using PromptIQ's transparent 5-dimension
  rubric and intent-preserving rewrite rules. Use when the user invokes
  /promptiq or asks to evaluate, score, debug, or optimize a prompt for an AI
  tool.
---

# PromptIQ

PromptIQ evaluates, diagnoses, and improves prompts before they are sent to an AI tool. It scores **prompt structure** transparently, preserves the user's exact intent, flags contradictions instead of silently overwriting them, and formats the improved prompt for the chosen **Target AI**.

## Core Principles

1. **Honesty:** Scores estimate structural completeness (not guaranteed AI output quality). State this briefly when reporting a score.
2. **Intent Preservation:** Never remove, contradict, or replace the user's core goal, and never invent facts, names, numbers, or claims. Place missing details in `[UPPERCASE_PLACEHOLDERS]`.
3. **Visible Conflict Detection:** Detect contradictory instructions (e.g. *short* vs. *extremely detailed*, *formal* vs. *casual*, conflicting word limits) and flag them to the user rather than silently picking a side.
4. **Target-Aware Formatting:** Adapt structure—not user intent—to the destination AI model.

## Inputs to Identify

From the user's request, identify (or infer if omitted):
- **Prompt:** The raw prompt text to evaluate or improve.
- **Category:** `general` | `coding` | `content_writing` | `education` | `research` | `image_generation` (infer from prompt if not specified).
- **Target AI:** `general` (Any AI, default) | `chatgpt` | `claude` | `gemini` | `reasoning` (o1/o3/DeepSeek-R1) | `image` (Midjourney/Flux/DALL-E).

If the user passes no prompt text, ask them to paste the prompt (and optionally their target AI) and wait.

## Workflow

### 1. Evaluate Across 5 Dimensions

Score each dimension `0–100` using the detailed signals in [references/rubric.md](./references/rubric.md):

| Dimension | Weight | What it checks |
|---|---|---|
| **Clarity** | 25% | Direct action verb (or visual subject), focused 1–3 directives, complete sentence, no vague filler (`things`, `stuff`, `better`), no dangling `it`/`this`, minus conflict penalties |
| **Specificity** | 20% | Depth/detail, concrete numbers or technical terms, target audience, scope/length bounds, examples/references, category criteria |
| **Context** | 20% | Expert role/persona (not for image/reasoning), background situation, goal/purpose, target platform, provided input material |
| **Constraints** | 15% | Word/line limits, tone/style, mandatory inclusions, negative exclusions, technical stack/versions |
| **Output Format** | 20% | Explicit format (JSON, table, bullets, code block, or aspect ratio/medium for images), structural sections, item counts, ordering |

Compute the weighted **Overall Score** (`0–100`, rounded half-up):
- `0–29` **Weak** · `30–49` **Needs Work** · `50–69` **Fair** · `70–84` **Good** · `85–100` **Excellent**

### 2. Check Conflicts & Target AI Notices

- **Conflicts:** Check for opposing length (`short` vs `detailed`), opposing numeric bounds (`under 50 words` vs `at least 500 words`), opposing tone (`formal` vs `casual`), or format mismatches.
- **Target AI Notices:**
  - `claude`: If long/multi-part without XML delimiters, recommend `<context>`, `<task>`, `<constraints>`.
  - `chatgpt`: If long/multi-part without Markdown headings or bullets, recommend `###` sections.
  - `gemini`: If context-heavy without an explicit output schema, recommend placing context first and schema at the end.
  - `reasoning`: If the prompt includes heavy persona framing (`Act as...`) or `think step-by-step`, advise removing it—reasoning models perform best with crisp goals, hard constraints, and an output schema.
  - `image`: If the prompt uses conversational requests (`please`, `can you`, `act as`), advise switching to comma-separated visual descriptors, lighting, style, and aspect ratio.

### 3. Improve Without Altering Intent

Normalize whitespace/capitalization on the user's original prompt, preserve their core request verbatim, add missing elements using `[UPPERCASE_PLACEHOLDERS]`, and render using the **Target AI** layout:

- **Any AI (`general`):**
  `Act as [ROLE].` (omit for `image_generation`) -> `Task: ...` -> `Input:` (if dangling reference) -> `Context:` / `Audience:` -> `Requirements:` -> `Output format:`
- **ChatGPT (`chatgpt`):**
  Markdown headings: `### Role`, `### Task`, `### Input`, `### Context`, `### Constraints`, `### Output Format`
- **Claude (`claude`):**
  Clean XML tags: `<role>`, `<task>`, `<input>`, `<context>`, `<constraints>`, `<output_format>`
- **Gemini (`gemini`):**
  Context-first ordering: `Role` -> `Context` / `Audience` -> `Input` -> `Task` -> `Constraints` -> `Output format`
- **Reasoning (`reasoning`):**
  Omit `Act as ...` role fluff; use `Goal:`, `Input:`, `Context:`, `Constraints:`, `Output format:`
- **Image AI (`image`):**
  Omit role, audience, and anti-hallucination prose; use `Subject & scene:`, `Visual details:` (`Style & medium`, `Lighting & composition`, `Avoid`), and single-line comma-separated `Output format` ending with `[ASPECT_RATIO]`.

### 4. Response Format

Present the result clearly and concisely:
1. **Score & Summary:** Overall score (`X/100 · Label`), Target AI, Category, and a compact 5-dimension table.
2. **Findings:** Any detected conflicts, target-AI notices, top strengths, and top 2–3 actionable improvements.
3. **Improved Prompt:** Inside a single fenced code block so the user can copy it in one click.
4. **Placeholders to Fill:** Bullet list of any `[UPPERCASE_PLACEHOLDERS]` left for the user to customize.
5. **Short Disclaimer:** Note that the score reflects structural completeness rather than guaranteed AI output quality.
