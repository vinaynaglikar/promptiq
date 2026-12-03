# PromptIQ Prompt Improvement Workflow

Use this procedure for `/promptiq improve` or the improvement stage of PromptIQ.

## Non-Negotiable Rules

1. **Preserve User Intent:** Normalize whitespace, capitalize the first letter, and ensure terminal punctuation (`.`, `!`, or `?`). Do **not** paraphrase, delete, or override the user's core instruction.
2. **Never Invent Facts:** Do not fabricate version numbers, audience demographics, word counts, dates, sources, or brand names. Use `[UPPERCASE_PLACEHOLDERS]` for every missing piece of information.
3. **Never Silently Resolve Conflicts:** If conflicts were detected, surface a `conflict_warning` explaining the contradiction and asking the user which instruction to keep.
4. **Honest Re-Scoring:** When calculating the improved prompt's structural score, strip all `[UPPERCASE_PLACEHOLDERS]` first so unfilled placeholders do not inflate the score.

---

## Step 1: Build Domain-Relevant, Proportional Sections

Only include sections relevant to the prompt's intent (`Role`, `Task` / Objective, `Input`, `Context`, `Target Audience`, `Requirements`, `Technical Specifications`, `Constraints`, `Expected Output`, `Quality & Validation Criteria`).

- Keep placeholders minimal (typically 1–3 high-signal placeholders) and explain what each placeholder requires.
- Never assume an unspecified business type, never force full source code when a plan/UI/UX output fits better, and never expand a simple prompt into an enterprise project.
- Preserve stated technologies or visual preferences verbatim (e.g., `React and Node.js`, `Java Spring Boot`, `dark mode`).

Based on the original evaluation:

1. **Role** *(skip if `role_persona` already matched, `category == "image_generation"`, `target_model == "image"`, or `target_model == "reasoning"`)*:
   - `coding`: `Act as an experienced software engineer.`
   - `content_writing`: `Act as an experienced content writer.`
   - `education`: `Act as an experienced teacher.`
   - `research`: `Act as a careful research assistant.`
   - `general`: `Act as a knowledgeable assistant.`
   - *Note for `reasoning`:* Record that persona framing was intentionally omitted because reasoning models perform better with direct task framing.
2. **Task** *(always included)*: Normalized original prompt text verbatim.
3. **Input** *(if dangling pronoun reference detected)*: `[PASTE_THE_TEXT_OR_CODE_HERE]`.
4. **Context & Audience** *(if `context < 70` or no `audience_stated`, except image mode)*:
   - `Context: [WHO_YOU_ARE_AND_WHY_YOU_NEED_THIS]`
   - `Audience: [TARGET_AUDIENCE]`
5. **Constraints / Requirements** *(if `constraints < 70`)*:
   - For `image`:
     - `- Style & medium: [ART_STYLE_OR_MEDIUM]`
     - `- Lighting & composition: [LIGHTING_AND_COMPOSITION]`
     - `- Avoid: [NEGATIVE_CONSTRAINTS]`
   - For `coding`:
     - `- Language & Version: [LANGUAGE_AND_VERSION]`
     - `- Testing: [TEST_FRAMEWORK_OR_CASES]`
   - For other text categories:
     - `- Tone: [TONE]`
     - `- Length: [WORD_COUNT] words`
   - Plus safe anti-hallucination rule (for all non-image categories/targets):
     - `- Do not invent facts, statistics, or sources; say so if you are unsure.`
6. **Output Format** *(if `output_format < 70`)*:
   - `general`: `Respond in clear, well-organized paragraphs, or use bullet points where helpful.`
   - `coding`: `Provide the code in a single fenced code block, followed by a brief explanation of how it works.`
   - `content_writing`: `Structure the piece with a title, an introduction, clearly headed sections, and a conclusion.`
   - `education`: `Organize as: overview, step-by-step explanation, worked example, and a short practice question.`
   - `research`: `Organize as: summary, key findings (bulleted), limitations, and a list of sources. Do not fabricate sources; state uncertainty.`
   - `image_generation` / `image`: `Output a single descriptive image prompt on one line, comma-separated, ending with aspect ratio.`

---

## Step 2: Format for the Selected Target AI

- **`general` (Any AI):**
  Plain labeled blocks: Role sentence -> `Task: ...` -> `Input:` -> `Context:` / `Audience:` -> `Requirements:` -> `Output format:`
- **`chatgpt`:**
  Markdown headings: `### Role`, `### Task`, `### Input`, `### Context`, `### Constraints`, `### Output Format`
- **`claude`:**
  XML tag delimiters: `<role>...</role>`, `<task>...</task>`, `<input>...</input>`, `<context>...</context>`, `<constraints>...</constraints>`, `<output_format>...</output_format>`
- **`gemini`:**
  Context-first ordering: Role -> `Context:` / `Audience:` -> `Input:` -> `Task:` -> `Constraints:` -> `Output format:`
- **`reasoning` (`o1/o3/R1`):**
  No role block; `Goal:` -> `Input:` -> `Context:` -> `Constraints:` -> `Output format:`
- **`image`:**
  `Subject & scene:` -> `Visual details:` -> `Output format:`

---

## Step 3: Explain Changes & List Placeholders

Summarize each structural change (`added_role`, `added_placeholder`, `added_constraint`, `added_output_format`, `target_model_style`, `conflict_warning`) and extract every unique `[UPPERCASE_PLACEHOLDER]` in order of appearance.
