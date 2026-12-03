import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_evaluate_accepts_target_model_and_returns_notices():
    resp = client.post("/api/evaluate", json={
        "prompt": "Act as a senior Python developer and think step-by-step to write a CSV parser function.",
        "category": "coding",
        "target_model": "reasoning"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["target_model"] == "reasoning"
    assert any("Reasoning models" in n for n in data["notices"])


def test_evaluate_rejects_invalid_target_model():
    resp = client.post("/api/evaluate", json={
        "prompt": "Explain gravity.",
        "category": "general",
        "target_model": "unknown_model"
    })
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"


def test_improve_for_claude_uses_xml_tags_and_raises_score():
    resp = client.post("/api/improve", json={
        "prompt": "Write a blog post about healthy eating.",
        "category": "content_writing",
        "target_model": "claude",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["target_model"] == "claude"
    assert "<task>" in data["improved_prompt"]
    assert "</task>" in data["improved_prompt"]
    assert "<output_format>" in data["improved_prompt"]
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_improve_for_chatgpt_uses_markdown_headings():
    resp = client.post("/api/improve", json={
        "prompt": "Create a Python script to parse CSV files.",
        "category": "coding",
        "target_model": "chatgpt",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["target_model"] == "chatgpt"
    assert "### Task" in data["improved_prompt"]
    assert "### Output Format" in data["improved_prompt"]
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_improve_for_reasoning_omits_persona_role():
    resp = client.post("/api/improve", json={
        "prompt": "Create a Python script to parse CSV files.",
        "category": "coding",
        "target_model": "reasoning",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["target_model"] == "reasoning"
    assert "Act as " not in data["improved_prompt"]
    assert "Goal: Create a Python script to parse CSV files." in data["improved_prompt"]
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_history_persists_target_model():
    eval_resp = client.post("/api/evaluate", json={
        "prompt": "Summarize recent research on battery recycling.",
        "category": "research",
        "target_model": "gemini"
    })
    assert eval_resp.status_code == 200
    eval_id = eval_resp.json()["evaluation_id"]

    hist_resp = client.get("/api/history")
    assert hist_resp.status_code == 200
    item = next((i for i in hist_resp.json()["items"] if i["id"] == eval_id), None)
    assert item is not None
    assert item["target_model"] == "gemini"

    del_resp = client.delete(f"/api/history/{eval_id}")
    assert del_resp.status_code == 200
