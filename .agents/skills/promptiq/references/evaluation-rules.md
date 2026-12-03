# PromptIQ Evaluation Rules (Deterministic Rubric)

These rules mirror PromptIQ's deterministic Python scoring engine (`backend/app/evaluation/`). Every dimension scores `0–100`.

## Dimension Weights & Qualitative Labels

| Dimension | Weight |
|---|---|
| Clarity | 25% |
| Specificity | 20% |
| Context | 20% |
| Constraints | 15% |
| Output Format | 20% |

**Overall Score:** `round_half_up(0.25*Clarity + 0.20*Specificity + 0.20*Context + 0.15*Constraints + 0.20*OutputFormat)` clamped to `0–100`.

**Labels:** `0–29` Weak · `30–49` Needs Work · `50–69` Fair · `70–84` Good · `85–100` Excellent.

---

## 1. Clarity (25%)

- **Action verb / visual subject (+25):**
  - Non-image categories: imperative verb (`write`, `create`, `explain`, `generate`, `summarize`, `build`, `analyze`, `compare`, `list`, `translate`, `fix`, `debug`, `design`, `describe`, `plan`, `draft`, `review`, `convert`, `calculate`).
  - `image_generation`: imperative verb OR clear visual subject noun phrase.
- **Focused task (+15):** `<= 3` distinct imperative verbs (+15); `4–5` (+8); `> 5` (0).
- **Prompt length (+20):** `>= 10` words (+20); `5–9` words (+10); `< 5` words (0).
- **Complete request (+10):** `>= 6` words OR ends with `.`, `!`, or `?`.
- **No vague filler words (+15):** Awarded only when `words >= 5` and `content_words >= 3`. `0` vague words (`something`, `stuff`, `things`, `better`, `good`, `nice`, `best`, `etc`, `whatever`, `kind of`, `sort of`) = +15; `1` vague word = +8; `>= 2` = 0.
- **Content words (+15):** At least `3` non-stopword alphanumeric words outside code fences/quotes.
- **Penalties:**
  - **Dangling reference (-15):** Starts with `it`/`this`/`that`/`these`/`those` or `<verb> it/this/that` with no quoted text or fenced code antecedent.
  - **Detected conflicts (-20 each, max -40):** Subtracts 20 points per detected conflict (capped at 40).

---

## 2. Specificity (20%)

- **Word depth (+30):** `>= 60` words (+30); `25–59` (+20); `10–24` (+10); `< 10` (0).
- **Concrete specifics (+20):** Count of digits + quoted strings + mid-sentence capitalized technical/entity names (`>= 3`: +20; `1–2`: +10; `0`: 0).
- **Audience stated (+15):** e.g., `for beginners`, `for developers`, `to a 10-year-old`, `audience:`.
- **Scope / depth stated (+15):** e.g., `detailed`, `in-depth`, `brief`, `step-by-step`, `concise`, `under N words`.
- **Example / reference (+10):** e.g., `for example`, `e.g.`, `such as`, `like this`, `analogy`.
- **Category-specific detail (+10):** Language/framework for `coding`, content type for `content_writing`, learner level for `education`, timeframe/citations for `research`, visual/style/aspect descriptors for `image_generation`, or `>= 1` concrete entity for `general`.

---

## 3. Context (20%)

- **Role / persona (+20):** `Act as...`, `You are a...`, `Role:` (not scored/required for `image_generation`).
- **Background / situation (+25):** `I am...`, `my project`, `background:`, `context:` (or setting/time/lighting for `image_generation`).
- **Goal / purpose (+20):** `so that`, `in order to`, `the goal is`, `purpose`, `objective`.
- **Use-case / platform (+15):** `for a blog`, `for a REST API`, `for production`, `for my class`.
- **Input / reference material (+20):** Quoted text, fenced code block, or explicit `input material:` / `source:`.

---

## 4. Constraints (15%)

- **Length / size limit (+25):** Numeric bounds (`under 150 words`, `at most 60 lines`) or explicit length keywords (`short`, `concise`, `brief`).
- **Tone / style (+20):** `formal`, `casual`, `professional`, `friendly`, `technical`, `academic`, `cinematic`, `minimalist`, etc.
- **Mandatory inclusions (+20):** `must include`, `should include`, `with type hints`, `unit tests`, `examples`, `citations`.
- **Negative exclusions (+20):** `do not`, `don't`, `avoid`, `without`, `never`, `no text`, `no people`.
- **Technical / tooling constraint (+15):** Language/framework/tooling (`using FastAPI`, `in Python`, `4k`, `16:9`, etc.).

---

## 5. Output Format (20%)

- **Explicit format (+40):** `JSON`, `CSV`, `markdown`, `table`, `bullet points`, `numbered`, `code block`, `paragraphs`, `short story`; for `image_generation`, aspect ratio (`16:9`, `1:1`), resolution (`4k`, `8k`), or visual medium (`photo`, `illustration`, `oil painting`).
- **Internal structure (+25):** `sections`, `headings`, `title`, `columns`, `fields`, `introduction`, `conclusion`.
- **Output quantity (+15):** Exact item counts (`5 bullet points`, `3 paragraphs`, `at most 3 points`).
- **Ordering / template (+20):** `first`, `then`, `followed by`, `step 1`, `finally`.

---

## 6. Conflict Detection Rules (Non-Scoring Penalty Trigger)

1. **Length conflict:** (`short` | `brief` | `concise`) AND (`detailed` | `comprehensive` | `in-depth` | `exhaustive`).
2. **Numeric conflict:** `under/at most X <unit>` AND `at least/more than Y <unit>` where `X < Y`.
3. **Tone conflict:** `formal` AND (`casual` | `informal` | `slangy`).
4. **Audience conflict:** (`beginner` | `simple` | `eli5`) AND (`advanced` | `expert-level` | `graduate-level`).
5. **Format conflict:** (`bullet points` | `list`) AND (`paragraph only` | `no bullet points` | `no lists`), OR `json` AND `plain text only`.
6. **Inclusion/exclusion conflict:** `include X` AND (`do not include X` | `avoid X` | `without X`).

---

## 7. Target AI Notices (Advisory, Non-Scoring)

- **`claude`:** If prompt has `>= 50` words without XML tags (`<tag>`), advise separating instructions, context, and data with XML tags.
- **`chatgpt`:** If prompt has `>= 50` words without Markdown headings or lists, advise structuring multi-part rules with `###` headings or bullets.
- **`gemini`:** If prompt has `>= 50` words and `output_format < 50`, advise putting context before the task and defining an explicit output schema at the end.
- **`reasoning`:** If a persona (`Act as...`) or chain-of-thought phrase (`step-by-step`, `chain of thought`, `think carefully`) is present, advise omitting them in favor of crisp goals, constraints, and an output schema.
- **`image`:** If conversational requests (`act as`, `please`, `can you`, `write me`) appear, advise direct comma-separated visual descriptors, style, lighting, and aspect ratio.
- **Category/Model mismatch:** Warn if `image_generation` category is paired with a text model target, or if `image` target is paired with a non-image category.
