#!/usr/bin/env python3
"""
Packages the universal PromptIQ Agent Skill directory into PromptIQ-skill.zip
with a clean top-level `promptiq/` root directory compatible with Claude.ai
Skills ZIP upload and standard Agent Skills extractors.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = SKILL_DIR.parent / "PromptIQ-skill.zip"

EXCLUDED_PARTS = {"__pycache__", ".pytest_cache", ".DS_Store"}


def build_zip(output_path: Path = DEFAULT_OUTPUT) -> Path:
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(SKILL_DIR.rglob("*")):
            if not file_path.is_file():
                continue
            if any(part in EXCLUDED_PARTS for part in file_path.parts):
                continue
            if file_path.suffix in {".pyc", ".pyo"}:
                continue
            rel = file_path.relative_to(SKILL_DIR)
            arcname = Path("promptiq") / rel
            zf.write(file_path, arcname.as_posix())
    return output_path


def main() -> int:
    out = build_zip()
    with zipfile.ZipFile(out, "r") as zf:
        names = zf.namelist()
    print(f"Created {out} ({len(names)} files):")
    for n in names:
        print(f"  - {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
