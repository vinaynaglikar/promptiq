# PromptIQ for Claude Code

## Discovery & Installation
- **Project skill (shared via git):** Copy `promptiq/` to `.claude/skills/promptiq/` in your project root.
- **Personal skill (all projects):** Copy `promptiq/` to `~/.claude/skills/promptiq/`.

## Invocation
- **Manual (slash command):** Type `/promptiq` (e.g., `/promptiq improve target: claude | Write a Python CSV parser`) where slash-skill invocation is enabled.
- **Automatic:** Ask Claude Code to evaluate, score, or optimize a prompt; it matches the `description` in `SKILL.md` frontmatter and loads `./references/` as needed.

## Script Execution
- Supported via Bash tool (`python3 scripts/promptiq_cli.py ...`) when Python 3.10+ is installed locally.

## Verification Status
- **Format verified:** Directory name (`promptiq`), `SKILL.md` frontmatter, and relative paths conform to the Agent Skills specification used by Claude Code.
- **Requires manual platform verification:** Live invocation inside a Claude Code CLI/IDE session on your machine.
