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

From the user's message, identify (or infer if omitted):
- **Prompt:** The raw prompt text to evaluate or improve.
- **Category:** `general` | `coding` | `content_writing` | `education` | `research` | `image_generation` (infer from prompt if omitted).
- **Target AI:** `general` (Any AI, default) | `chatgpt` | `claude` | `gemini` | `reasoning` (o1/o3/R1) | `image` (Midjourney/Flux/DALL-E).

If the user gives no prompt text, ask them to paste their prompt (and optional Target AI) and wait.

## 5-Dimension Scoring Rubric (0–100 each)

Score each dimension transparently using these weighted signals:

1. **Clarity (25%):**
   - Clear imperative action verb (or visual subject noun phrase for `image_generation`): +25
   - Focused task (1–3 distinct directives): +15 (`4–5`: +8, `>5`: 0)
   - Adequate length (`>= 10` words): +15 (`5–9`: +8)
   - Complete sentence with terminal punctuation: +15
   - No vague filler (`stuff`, `things`, `something`, `better`, `good`, `nice`, `fix it`): +15
   - Meaningful content words present: +15
   - Penalties: dangling pronoun reference (`it`/`this`/`that` with no referent): -15; each detected conflict: -15 (capped)
2. **Specificity (20%):**
   - Depth (`>= 40` words: +25, `15–39`: +12), concrete numbers/versions/technical terms (up to +25), stated audience (+15), scope/depth bounds (+15), example/reference (+10), category-specific parameters (+10).
3. **Context (20%):**
   - Expert role/persona (+20, omitted for `image_generation`/`reasoning`), background/situation (+25), goal/purpose (+20), target platform/medium (+15), input/reference material provided (+20).
4. **Constraints (15%):**
   - Length/size limit (+25), tone/style (+20), mandatory inclusions (+20), negative exclusions (+20), technical stack/versions (+15).
5. **Output Format (20%):**
   - Explicit format named (`JSON`, `markdown table`, `bullet points`, `code block`; or aspect ratio/resolution/medium for images: +40), internal sections/structure (+25), output item quantity (+15), ordering/sequence (+20).

Compute weighted **Overall Score** (`round_half_up(sum(score_i * weight_i))`, `0–100`):
- `0–29` **Weak** · `30–49` **Needs Work** · `50–69` **Fair** · `70–84` **Good** · `85–100` **Excellent**

## Target AI Notices & Formatting Rules

Surface relevant notices before rewriting:
- `claude`: If multi-part without XML tags, recommend `<context>`, `<task>`, `<constraints>`.
- `chatgpt`: If multi-part without Markdown headings or bullets, recommend `###` sections.
- `gemini`: If context-heavy without an explicit output schema, recommend context-first + explicit schema at the end.
- `reasoning`: If persona framing (`Act as...`) or `think step-by-step` appears, advise removing it—reasoning models perform best with crisp goals, hard constraints, and an output schema.
- `image`: If conversational requests (`please`, `can you`, `act as`) appear, advise direct comma-separated visual descriptors, style, lighting, and aspect ratio.

Preserve the user's normalized wording verbatim, fill missing context/constraints/output-format with `[UPPERCASE_PLACEHOLDERS]`, add `"Do not invent facts, statistics, or sources; say so if you are unsure."` (omit for `image`/`image_generation`), and format by Target AI:

- **Any AI (`general`):** `Act as [ROLE].` (omit for `image_generation`) -> `Task:` -> `Input:` (if dangling ref) -> `Context:` / `Audience:` -> `Requirements:` -> `Output format:`
- **ChatGPT (`chatgpt`):** Markdown headings `### Role`, `### Task`, `### Input`, `### Context`, `### Constraints`, `### Output Format`
- **Claude (`claude`):** Clean XML tags `<role>`, `<task>`, `<input>`, `<context>`, `<constraints>`, `<output_format>`
- **Gemini (`gemini`):** Context-first order: `Role` -> `Context` / `Audience` -> `Input` -> `Task` -> `Constraints` -> `Output format`
- **Reasoning (`reasoning`):** Omit `Act as ...` role fluff; use `Goal:`, `Input:`, `Context:`, `Constraints:`, `Output format:`
- **Image AI (`image`):** Omit role, audience, and anti-hallucination prose; use `Subject & scene:`, `Visual details:` (`Style & medium`, `Lighting & composition`, `Avoid`), and single-line comma-separated `Output format` ending with `[ASPECT_RATIO]`.

**Category Defaults:**
- *Roles:* `coding` -> `an experienced software engineer`; `content_writing` -> `an experienced content writer`; `education` -> `an experienced teacher`; `research` -> `a careful research assistant`; `general` -> `a knowledgeable assistant`.
- *Output Formats:* `general` -> clear paragraphs or bullets; `coding` -> single fenced code block + brief explanation; `content_writing` -> title, intro, headed sections, conclusion; `education` -> overview, step-by-step explanation, worked example, practice question; `research` -> summary, bulleted findings, limitations, sources (no fabrication); `image_generation` -> single comma-separated line ending with aspect ratio `[ASPECT_RATIO]`.

## Response Structure

1. **Score & Summary:** Overall score (`X/100 · Label`), Target AI, Category, and a compact 5-dimension table.
2. **Findings:** Any detected conflicts, Target AI notices, strengths, and top 2–3 suggestions.
3. **Improved Prompt:** Inside a single fenced code block for one-click copy.
4. **Placeholders to Fill:** Bullet list of `[UPPERCASE_PLACEHOLDERS]` remaining.
5. **Disclaimer:** Brief note that the score reflects structural completeness, not guaranteed AI output quality.
