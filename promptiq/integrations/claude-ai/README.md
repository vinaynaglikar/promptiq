# PromptIQ for Claude.ai (Web & Desktop Skills)

## Discovery & Installation
1. Use the pre-built `PromptIQ-skill.zip` (or generate it with `python scripts/package_skill.py`).
   - Inside the ZIP, all files sit under a single top-level `promptiq/` directory matching `name: promptiq` in `SKILL.md`.
2. In Claude.ai, open **Customize > Skills** (or **Settings > Capabilities > Skills**, depending on your UI version).
3. Click **Create skill** / **Upload a skill** and upload `PromptIQ-skill.zip`.

## Invocation
- **Manual:** Enable the `promptiq` skill on a chat or mention it explicitly (e.g., *"Use the promptiq skill to analyze this prompt"*). Slash-command syntax (`/promptiq`) is not guaranteed in the Claude.ai web composer.
- **Automatic:** Claude activates the skill when your message asks to evaluate, score, or improve a prompt.

## Script Execution & Limitations
- Claude.ai's web sandbox may restrict or disable arbitrary local script execution depending on your plan and code-execution settings. When Python is unavailable, Claude follows `./references/evaluation-rules.md`, `./references/prompt-analysis.md`, and `./references/prompt-improvement.md` directly via LLM reasoning (scores are close heuristic estimates rather than deterministic Python regex output).

## Verification Status
- **ZIP & spec verified:** `PromptIQ-skill.zip` structure (`promptiq/SKILL.md` at archive root) and frontmatter validated locally.
- **Requires manual platform verification:** Uploading `PromptIQ-skill.zip` inside the Claude.ai web UI.
