import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "ollama" in data
    assert "available" in data["ollama"]
    assert "model" in data["ollama"]


def test_evaluate_endpoint_success():
    payload = {
        "prompt": "Write a blog post about healthy eating.",
        "category": "content_writing"
    }
    resp = client.post("/api/evaluate", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["evaluation_id"] > 0
    assert data["category"] == "content_writing"
    assert "overall_score" in data
    assert "scores" in data
    assert "clarity" in data["scores"]
    assert "disclaimer" in data
    assert "PromptIQ scores are heuristic estimates" in data["disclaimer"]


def test_evaluate_empty_prompt():
    payload = {
        "prompt": "   ",
        "category": "general"
    }
    resp = client.post("/api/evaluate", json=payload)
    assert resp.status_code == 422
    data = resp.json()
    assert "error" in data
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert data["error"]["message"] == "Please enter a prompt to evaluate."


def test_evaluate_too_long_prompt():
    # Prompt 10: 5001 characters
    payload = {
        "prompt": "a" * 5001,
        "category": "general"
    }
    resp = client.post("/api/evaluate", json=payload)
    assert resp.status_code == 422
    data = resp.json()
    assert "error" in data
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert data["error"]["message"] == "Prompt must be between 1 and 5000 characters."


def test_evaluate_invalid_category():
    payload = {
        "prompt": "Explain gravity.",
        "category": "non_existent_category"
    }
    resp = client.post("/api/evaluate", json=payload)
    assert resp.status_code == 422
    data = resp.json()
    assert data["error"]["code"] == "VALIDATION_ERROR"


def test_evaluate_rejects_unknown_fields():
    payload = {
        "prompt": "Explain gravity.",
        "category": "general",
        "extra_field": "not_allowed"
    }
    resp = client.post("/api/evaluate", json=payload)
    assert resp.status_code == 422
    data = resp.json()
    assert data["error"]["code"] == "VALIDATION_ERROR"


def test_non_english_notice():
    # French prompt
    payload = {
        "prompt": "Écrivez un poème romantique sur la beauté de la nature printanière et des fleurs.",
        "category": "content_writing"
    }
    resp = client.post("/api/evaluate", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert any("tuned for English prompts" in n for n in data["notices"])
