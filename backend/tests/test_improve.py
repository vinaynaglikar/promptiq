import pytest
from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient
from app.main import app
from app.evaluation.scorer import evaluate_prompt

client = TestClient(app)


def test_improve_rule_based_preserves_intent_and_raises_score():
    """Calibration prompt 3: Write a blog post about healthy eating."""
    orig_prompt = "Write a blog post about healthy eating."
    resp = client.post("/api/improve", json={
        "prompt": orig_prompt,
        "category": "content_writing",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["mode_used"] == "rule"
    # Intent preservation: original wording verbatim in Task section
    assert "Task: Write a blog post about healthy eating." in data["improved_prompt"]
    # Placeholders present
    assert len(data["placeholders"]) > 0
    # Score strictly higher than original
    orig_score = data["original_evaluation"]["overall_score"]
    improved_score = data["improved_evaluation"]["overall_score"]
    assert improved_score > orig_score, f"Improved score {improved_score} not > original {orig_score}"
    # Diff segments returned
    assert len(data["diff"]) > 0
    assert any(s["type"] == "equal" for s in data["diff"])


def test_improve_preserves_calibration_prompts_intent():
    """Verify improved score >= original for calibration prompts #1, #2, #7, #8."""
    prompts = [
        ("write code", "general"),
        ("Make it better.", "general"),
        ("Explain photosynthesis to a 10-year-old in under 150 words using a simple analogy, as a short story.", "education"),
        ("Summarize recent research on intermittent fasting.", "research"),
    ]
    for prompt, category in prompts:
        resp = client.post("/api/improve", json={"prompt": prompt, "category": category, "mode": "rule"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]
        assert len(data["placeholders"]) > 0


def test_improve_conflict_handling():
    """Prompt 5: Conflicting instructions should report a conflict warning in changes, not resolve it."""
    prompt = "Write a very short and extremely detailed summary of the article, in under 50 words but at least 500 words, in a formal and casual tone."
    resp = client.post("/api/improve", json={"prompt": prompt, "category": "general", "mode": "rule"})
    assert resp.status_code == 200
    data = resp.json()
    conflict_changes = [c for c in data["changes"] if c["type"] == "conflict_warning"]
    assert len(conflict_changes) > 0
    assert any("Conflict detected" in c["description"] for c in conflict_changes)


@pytest.mark.asyncio
async def test_improve_ollama_fallback_when_unreachable():
    """When mode=ai but Ollama is unreachable, returns 200, mode_used='rule', and fallback_reason."""
    with patch("app.services.improvement_service.check_ollama_availability", new_callable=AsyncMock) as mock_avail:
        mock_avail.return_value = False
        resp = client.post("/api/improve", json={
            "prompt": "Create a python script to parse CSV files.",
            "category": "coding",
            "mode": "ai"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["mode_requested"] == "ai"
        assert data["mode_used"] == "rule"
        assert data["fallback_reason"] == "ollama_unreachable"
        assert data["improved_prompt"] is not None
