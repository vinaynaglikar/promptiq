#!/usr/bin/env python3
"""
Validates the PromptIQ universal Agent Skill against the agentskills.io specification:
- YAML frontmatter keys, types, and length limits
- Directory structure and relative file references
- Sample prompt CLI execution (`analyze` and `improve`)
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

SKILL_DIR = Path(__file__).resolve().parent.parent


def parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$", text)
    if not match:
        raise ValueError("SKILL.md must begin with YAML frontmatter delimited by '---'.")

    yaml_block, body = match.group(1), match.group(2)
    meta: Dict[str, str] = {}
    current_key = None
    multiline_lines: List[str] = []

    for raw_line in yaml_block.splitlines():
        if re.match(r"^[a-zA-Z0-9_-]+:\s*", raw_line):
            if current_key is not None and multiline_lines:
                meta[current_key] = " ".join(multiline_lines).strip()
                multiline_lines = []
            key, val = raw_line.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val in (">-", "|", ">", "|-"):
                current_key = key
                multiline_lines = []
            else:
                meta[key] = val.strip('"').strip("'")
                current_key = key if val == "" else None
        elif current_key is not None and (raw_line.startswith("  ") or raw_line.strip() == ""):
            if raw_line.strip():
                multiline_lines.append(raw_line.strip())

    if current_key is not None and multiline_lines:
        meta[current_key] = " ".join(multiline_lines).strip()

    return meta, body


def validate_frontmatter(skill_md: Path) -> List[str]:
    errors: List[str] = []
    text = skill_md.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)

    name = meta.get("name", "")
    desc = meta.get("description", "")

    if not name:
        errors.append("Missing required frontmatter field: 'name'.")
    else:
        if len(name) > 64:
            errors.append(f"'name' exceeds 64 chars ({len(name)}).")
        if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", name):
            errors.append(f"'name' ('{name}') must be lowercase alphanumeric with single hyphens.")
        if skill_md.parent.name.lower() != name:
            errors.append(f"Parent directory '{skill_md.parent.name}' should match skill name '{name}'.")

    if not desc:
        errors.append("Missing required frontmatter field: 'description'.")
    elif len(desc) > 1024:
        errors.append(f"'description' exceeds 1024 chars ({len(desc)}).")

    if "compatibility" in meta and len(meta["compatibility"]) > 500:
        errors.append(f"'compatibility' exceeds 500 chars ({len(meta['compatibility'])}).")

    if not body.strip():
        errors.append("SKILL.md markdown body is empty.")

    return errors


def validate_links_and_structure(skill_dir: Path) -> List[str]:
    errors: List[str] = []
    required_files = [
        "SKILL.md",
        "README.md",
        "LICENSE",
        "references/prompt-analysis.md",
        "references/prompt-improvement.md",
        "references/evaluation-rules.md",
        "scripts/promptiq_cli.py",
        "scripts/validate_skill.py",
        "scripts/package_skill.py",
        "assets/sample-prompts.json",
        "integrations/antigravity/README.md",
        "integrations/claude-code/README.md",
        "integrations/claude-ai/README.md",
        "integrations/codex/README.md",
        "integrations/chatgpt/README.md",
        "integrations/cursor/README.md",
    ]
    for rel in required_files:
        p = skill_dir / rel
        if not p.is_file():
            errors.append(f"Missing required file: {rel}")

    # Verify all relative markdown links in SKILL.md and README.md resolve cleanly
    for md_name in ("SKILL.md", "README.md"):
        md_path = skill_dir / md_name
        if not md_path.is_file():
            continue
        content = md_path.read_text(encoding="utf-8")
        for link in re.findall(r"\[[^\]]+\]\((\./[^)#\s]+)\)", content):
            target = (md_path.parent / link).resolve()
            if not target.exists():
                errors.append(f"Broken relative link in {md_name}: {link}")

    return errors


def validate_cli_execution(skill_dir: Path) -> List[str]:
    errors: List[str] = []
    cli = skill_dir / "scripts" / "promptiq_cli.py"
    samples_path = skill_dir / "assets" / "sample-prompts.json"
    if not cli.is_file() or not samples_path.is_file():
        return ["Cannot run CLI tests because CLI or sample-prompts.json is missing."]

    samples = json.loads(samples_path.read_text(encoding="utf-8"))
    for s in samples:
        for action in ("analyze", "improve"):
            proc = subprocess.run(
                [
                    sys.executable,
                    str(cli),
                    action,
                    s["text"],
                    "--category",
                    s["category"],
                    "--target-model",
                    s["target_model"],
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                errors.append(f"CLI {action} failed for '{s['title']}': {proc.stderr.strip()}")
                continue
            data = json.loads(proc.stdout)
            if action == "analyze" and "overall_score" not in data:
                errors.append(f"CLI analyze missing overall_score for '{s['title']}'")
            if action == "improve":
                if "improved_prompt" not in data:
                    errors.append(f"CLI improve missing improved_prompt for '{s['title']}'")
                elif data["improved_evaluation"]["overall_score"] < data["original_evaluation"]["overall_score"]:
                    errors.append(f"CLI improve score regressed for '{s['title']}'")

    # Verify validation error handling on empty input
    empty_proc = subprocess.run(
        [sys.executable, str(cli), "analyze", "   ", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if empty_proc.returncode == 0:
        errors.append("CLI should return non-zero exit code for empty prompt.")

    return errors


def main() -> int:
    errors: List[str] = []
    skill_md = SKILL_DIR / "SKILL.md"
    if not skill_md.is_file():
        print(f"FAIL: {skill_md} not found.", file=sys.stderr)
        return 1

    errors.extend(validate_frontmatter(skill_md))
    errors.extend(validate_links_and_structure(SKILL_DIR))
    errors.extend(validate_cli_execution(SKILL_DIR))

    if errors:
        print("Skill validation FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("Skill validation PASSED: frontmatter, structure, links, and CLI execution verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
