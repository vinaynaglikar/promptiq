# PromptIQ for Cursor

## Discovery & Installation
- **Workspace skill:** Copy `promptiq/` to `.cursor/skills/promptiq/` (or `.agents/skills/promptiq/` in Cursor versions supporting the shared `.agents` path).
- **User / Global skill:** Copy `promptiq/` to `~/.cursor/skills/promptiq/`.

## Invocation
- **Manual:** In Cursor Agent / Chat, type `/promptiq` (where slash-skill completion is enabled) or mention *"Use the promptiq skill..."*.
- **Automatic:** Cursor reads `SKILL.md` metadata and activates PromptIQ automatically when you ask to evaluate, audit, or rewrite prompts.

## Script Execution
- Supported via Cursor's terminal tool (`python scripts/promptiq_cli.py ...`) when Python 3.10+ is available.

## Verification Status
- **Format verified:** Conforms to Agent Skills `SKILL.md` specification and `.cursor/skills/` layout.
- **Requires manual platform verification:** Live discovery and invocation inside your Cursor IDE version.
