# PromptIQ for OpenAI Codex

## Discovery & Installation
- **Workspace skill:** Copy `promptiq/` to `.agents/skills/promptiq/` or `.codex/skills/promptiq/` in your repository root.
- **Personal / Global skill:** Copy `promptiq/` to `~/.codex/skills/promptiq/`.

## Invocation
- **Manual:** Invoke explicitly where supported (e.g., `$promptiq` or `/promptiq`, depending on your Codex CLI/app version) or instruct Codex: *"Use the promptiq skill to evaluate/improve this prompt."*
- **Automatic:** Codex discovers `SKILL.md` frontmatter and activates the skill when you ask to evaluate, debug, or optimize a prompt.

## Script Execution
- Supported in Codex CLI / workspace sandbox when Python 3.10+ is available (`python3 scripts/promptiq_cli.py ...`).

## Verification Status
- **Format verified:** `.agents/skills/promptiq/SKILL.md` and `.codex/skills/` directory convention verified against the Agent Skills standard.
- **Requires manual platform verification:** Live invocation inside your OpenAI Codex CLI or desktop app session.
