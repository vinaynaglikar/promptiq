# PromptIQ Evaluation Rubric & Templates

## Scoring Weights

- **Clarity (25%)**
  - Clear imperative action verb (or clear visual subject noun phrase for `image_generation`): +25
  - Focused task (1–3 distinct directives): +15 (`4–5`: +8, `>5`: 0)
  - Adequate length (`>= 10` words): +15 (`5–9`: +8)
  - Complete request ending with punctuation: +15
  - No vague filler words (`stuff`, `things`, `something`, `better`, `good`, `nice`, `fix it`): +15
  - Meaningful content words present: +15
  - Penalties: dangling pronoun reference (`it`, `this`, `that` with no referent): -15; each detected conflict: -15 (capped)

- **Specificity (20%)**
  - Word depth (`>= 40` words: +25, `15–39`: +12)
  - Concrete numbers, versions, or named technical terms: up to +25
  - Stated target audience (`for beginners`, `for senior engineers`): +15
  - Stated scope or depth (`in-depth`, `step-by-step`, `under 150 words`): +15
  - Concrete example or reference pattern (`such as`, `e.g.`, `like this:`): +10
  - Category-specific parameters present: +10

- **Context (20%)**
  - Persona / role defined (`Act as...`, `You are a...`): +20
  - Background / situational context (`I am building...`): +25
  - Goal / purpose (`so that...`, `in order to...`): +20
  - Target platform or medium (`for a REST API`, `for a blog post`): +15
  - Input / reference material supplied (code block, quoted text, pasted input): +20

- **Constraints (15%)**
  - Length / size limit (`under 150 words`, `max 60 lines`, `3 paragraphs`): +25
  - Tone / style descriptor (`concise`, `formal`, `technical`, `friendly`): +20
  - Mandatory inclusions (`must include`, `with type hints and tests`): +20
  - Negative constraints / exclusions (`do not use...`, `no external libraries`, `avoid...`): +20
  - Technical constraints (language, framework, version): +15

- **Output Format (20%)**
  - Explicit format named (`JSON`, `markdown table`, `bullet points`, `code block`; or `16:9` / `4k` / `photography` for images): +40
  - Internal structure / sections (`introduction`, `key findings`, `conclusion`, `columns`): +25
  - Quantity of output items (`5 bullet points`, `3 examples`, `at most 3 points`): +15
  - Sequencing / order (`followed by...`, `step-by-step`): +20

## Category Defaults (for Improvement Engine)

- **Default Roles** (omitted for `image_generation` and `reasoning`):
  - `coding`: `an experienced software engineer`
  - `content_writing`: `an experienced content writer`
  - `education`: `an experienced teacher`
  - `research`: `a careful research assistant`
  - `general`: `a knowledgeable assistant`

- **Default Output Formats**:
  - `general`: `Respond in clear, well-organized paragraphs, or use bullet points where helpful.`
  - `coding`: `Provide the code in a single fenced code block, followed by a brief explanation of how it works.`
  - `content_writing`: `Structure the piece with a title, an introduction, clearly headed sections, and a conclusion.`
  - `education`: `Organize as: overview, step-by-step explanation, worked example, and a short practice question.`
  - `research`: `Organize as: summary, key findings (bulleted), limitations, and a list of sources. Do not fabricate sources; state uncertainty.`
  - `image_generation`: `Output a single descriptive image prompt on one line, comma-separated, ending with aspect ratio [ASPECT_RATIO].`

- **Default Anti-Hallucination Constraint** (omitted for `image_generation`):
  - `Do not invent facts, statistics, or sources; say so if you are unsure.`
