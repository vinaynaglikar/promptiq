import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_business_website_has_minimal_placeholders_and_3_tier_clarification():
    """Prompt 1: 'Create a website for my business.'"""
    resp = client.post("/api/improve", json={
        "prompt": "Create a website for my business.",
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "business_website"
    clar = data["clarification"]
    assert clar["needs_clarification"] is True
    assert len(clar["critical_missing"]) >= 2
    assert len(clar["optional_missing"]) >= 2
    assert len(clar["recommended_features"]) >= 3
    assert len(clar["questions"]) >= 3

    # Minimal placeholders (<= 3, no excessive bracket spam)
    assert 1 <= len(data["placeholders"]) <= 3
    assert "[BUSINESS_TYPE_AND_OFFERINGS]" in data["placeholders"]
    assert "[PRIMARY_GOAL_AND_AUDIENCE]" in data["placeholders"]
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_restaurant_website_context_aware_recommendations():
    """Prompt 2: 'Build a restaurant website.'"""
    resp = client.post("/api/improve", json={
        "prompt": "Build a restaurant website.",
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "restaurant_website"
    recs = " ".join(data["clarification"]["recommended_features"]).lower()
    assert "menu" in recs and "reservation" in recs and "hours" in recs
    assert "Menu" in data["improved_prompt"]
    assert "Reservations" in data["improved_prompt"]
    assert len(data["placeholders"]) <= 2
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_online_shopping_website_context_aware_and_proportional():
    """Prompt 3: 'Create an online shopping website.'"""
    resp = client.post("/api/improve", json={
        "prompt": "Create an online shopping website.",
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "ecommerce_website"
    recs = " ".join(data["clarification"]["recommended_features"]).lower()
    assert "catalog" in recs and "cart" in recs and "checkout" in recs and "order tracking" in recs
    assert len(data["placeholders"]) <= 2
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_personal_portfolio_recommends_projects_skills_testimonials_contact():
    """Prompt 4: 'Make a personal portfolio.'"""
    resp = client.post("/api/improve", json={
        "prompt": "Make a personal portfolio.",
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "portfolio_website"
    recs = " ".join(data["clarification"]["recommended_features"]).lower()
    assert "projects" in recs and "skills" in recs and "testimonials" in recs and "contact" in recs
    assert "Dark mode" not in data["improved_prompt"]  # Never assume dark mode unless stated
    assert len(data["placeholders"]) <= 2
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_startup_landing_page_focuses_on_conversion_and_ux():
    """Prompt 5: 'Build a landing page for a startup.'"""
    resp = client.post("/api/improve", json={
        "prompt": "Build a landing page for a startup.",
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "startup_landing_page"
    recs = " ".join(data["clarification"]["recommended_features"]).lower()
    assert "cta" in recs or "value proposition" in recs
    assert "lead" in recs
    assert len(data["placeholders"]) <= 2
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_five_website_prompts_produce_distinct_tailored_outputs():
    prompts = [
        "Create a website for my business.",
        "Build a restaurant website.",
        "Create an online shopping website.",
        "Make a personal portfolio.",
        "Build a landing page for a startup.",
    ]
    intents = set()
    outputs = set()
    for p in prompts:
        resp = client.post("/api/improve", json={"prompt": p, "category": "coding", "mode": "rule"})
        assert resp.status_code == 200
        d = resp.json()
        intents.add(d["detected_intent"])
        outputs.add(d["improved_prompt"])
    assert len(intents) == 5
    assert len(outputs) == 5


def test_preserve_stated_stack_and_deliverable_scope():
    resp_plan = client.post("/api/improve", json={
        "prompt": "Plan the architecture and wireframe for a restaurant website.",
        "category": "coding",
        "mode": "rule"
    })
    assert resp_plan.status_code == 200
    assert "wireframe" in resp_plan.json()["improved_prompt"].lower()
    assert "fenced code block" not in resp_plan.json()["improved_prompt"].lower()

    resp_stack = client.post("/api/improve", json={
        "prompt": "Develop a hospital management system using Java Spring Boot.",
        "category": "coding",
        "mode": "rule"
    })
    assert resp_stack.status_code == 200
    d = resp_stack.json()
    assert "Java" in d["improved_prompt"] and "Spring Boot" in d["improved_prompt"]
    assert "JUnit 5" in d["improved_prompt"]
