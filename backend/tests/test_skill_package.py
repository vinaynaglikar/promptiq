import json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT_DIR / "promptiq"
ZIP_PATH = ROOT_DIR / "PromptIQ-skill.zip"


def test_skill_validator_passes():
    validator = SKILL_DIR / "scripts" / "validate_skill.py"
    assert validator.is_file()
    proc = subprocess.run([sys.executable, str(validator)], capture_output=True, text=True, check=False)
    assert proc.returncode == 0, f"validate_skill failed:\n{proc.stdout}\n{proc.stderr}"


def test_cli_repo_and_standalone_fallback(tmp_path):
    # 1. Run from inside repo (delegates to backend/app)
    cli = SKILL_DIR / "scripts" / "promptiq_cli.py"
    proc_repo = subprocess.run(
        [sys.executable, str(cli), "improve", "Write a blog post about healthy eating.", "--category", "content_writing", "--target-model", "claude", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_repo.returncode == 0, proc_repo.stderr
    repo_data = json.loads(proc_repo.stdout)
    assert repo_data["engine"] == "repo"
    assert "<task>" in repo_data["improved_prompt"]
    assert repo_data["improved_evaluation"]["overall_score"] > repo_data["original_evaluation"]["overall_score"]

    # 2. Copy CLI standalone into tmp_path (no backend/ ancestor) to verify portable fallback
    standalone_cli = tmp_path / "promptiq_cli.py"
    standalone_cli.write_text(cli.read_text(encoding="utf-8"), encoding="utf-8")
    proc_standalone = subprocess.run(
        [sys.executable, str(standalone_cli), "improve", "Write a blog post about healthy eating.", "--category", "content_writing", "--target-model", "chatgpt", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_standalone.returncode == 0, proc_standalone.stderr
    fb_data = json.loads(proc_standalone.stdout)
    assert fb_data["engine"] == "portable_fallback"
    assert "### Task" in fb_data["improved_prompt"]
    assert fb_data["improved_evaluation"]["overall_score"] > fb_data["original_evaluation"]["overall_score"]


def test_zip_package_valid():
    packager = SKILL_DIR / "scripts" / "package_skill.py"
    proc = subprocess.run([sys.executable, str(packager)], capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr
    assert ZIP_PATH.is_file()

    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        names = set(zf.namelist())
    assert "promptiq/SKILL.md" in names
    assert "promptiq/README.md" in names
    assert "promptiq/LICENSE" in names
    assert "promptiq/references/evaluation-rules.md" in names
    assert "promptiq/scripts/promptiq_cli.py" in names
    assert not any("__pycache__" in n or n.endswith(".pyc") for n in names)
