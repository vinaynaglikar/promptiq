# PromptIQ for ChatGPT (Skills & Custom GPT Fallback)

## Discovery & Installation

### Option A: ChatGPT Skills (where supported)
- In ChatGPT environments that support Agent Skills / Skill bundles (such as ChatGPT desktop/workspace skill features), upload or import the `promptiq/` skill package (`PromptIQ-skill.zip`).

### Option B: Custom GPT / Project Instructions (works on all ChatGPT plans)
If your ChatGPT plan does not expose Skills upload:
1. Open **Explore GPTs > Create** (or a **ChatGPT Project**).
2. Paste the contents of `SKILL.md` into **Instructions** (remove the YAML `---` header if preferred).
3. Upload the three files from `references/` (`evaluation-rules.md`, `prompt-analysis.md`, `prompt-improvement.md`) into **Knowledge** so ChatGPT has the full deterministic rubric and rewrite templates without hitting instruction character limits.

## Invocation
- Slash commands like `/promptiq` are **not** supported as native UI commands in standard ChatGPT web chat; write natural requests or prefix your message with `promptiq analyze:` / `promptiq improve:` inside the Custom GPT or Project.

## Script Execution & Limitations
- Without Code Interpreter / script execution enabled on the skill, ChatGPT applies the rubric rules via LLM reasoning rather than running `scripts/promptiq_cli.py`. Scores will approximate PromptIQ's rubric rather than matching the Python regex engine bit-for-bit.

## Verification Status
- **Instruction sizing & knowledge files verified:** `SKILL.md` + `references/` prepared cleanly.
- **Requires manual platform verification:** Importing into your specific ChatGPT workspace/Custom GPT UI.
