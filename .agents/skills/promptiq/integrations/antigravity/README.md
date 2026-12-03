# PromptIQ for Google Antigravity

## Discovery & Installation
- **Workspace (project-only):** Copy this `promptiq/` folder to `.agents/skills/promptiq/` in your repository root.
- **Global (all projects):** Copy this `promptiq/` folder to `~/.gemini/config/skills/promptiq/` (`%USERPROFILE%\.gemini\config\skills\promptiq\` on Windows).
- Workspace skills take precedence over global skills if both exist.

## Invocation
- **Manual (slash command):** Start a new conversation and type `/promptiq <your prompt>`, `/promptiq analyze <prompt>`, or `/promptiq improve <prompt>`.
- **Automatic:** Ask naturally (e.g., *"Evaluate this prompt for Claude"*); Antigravity reads `SKILL.md` frontmatter and activates it when relevant.

## Script Execution
- Supported. Antigravity can execute `python ./scripts/promptiq_cli.py` for exact deterministic scoring.

## Verification Status
- **Verified locally:** Skill discovery in `.agents/skills/promptiq/` and `~/.gemini/config/skills/promptiq/`, plus `validate_skill.py` and `promptiq_cli.py`.
