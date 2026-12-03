import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_business_website_prompt_detects_missing_info_and_avoids_generic_placeholders():
    """Prompt 1: 'Create a website for my business.'"""
    prompt = "Create a website for my business."
    resp = client.post("/api/improve", json={
        "prompt": prompt,
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "business_website"
    assert data["clarification"]["needs_clarification"] is True
    assert len(data["clarification"]["questions"]) >= 3

    missing_keys = {m["key"] for m in data["original_evaluation"]["missing_information"]}
    assert {"business_type", "website_purpose", "target_audience", "pages_and_features"}.issubset(missing_keys)

    # No lazy generic placeholders
    for old_ph in [
        "[WHO_YOU_ARE_AND_WHY_YOU_NEED_THIS]",
        "[TARGET_AUDIENCE]",
        "[LANGUAGE_AND_VERSION]",
        "[TEST_FRAMEWORK_OR_CASES]",
    ]:
        assert old_ph not in data["improved_prompt"]

    # Domain-specific placeholders + clear explanations
    assert "[BUSINESS_TYPE_AND_PRIMARY_GOAL]" in data["improved_prompt"]
    assert len(data["placeholder_guides"]) == len(data["placeholders"])
    assert all(g["description"] for g in data["placeholder_guides"])
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_ai_chatbot_prompt_addresses_vague_fast_and_smart():
    """Prompt 2: 'Make an AI chatbot that is fast and smart.'"""
    prompt = "Make an AI chatbot that is fast and smart."
    resp = client.post("/api/improve", json={
        "prompt": prompt,
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "ai_chatbot"
    assert "fast" in data["original_evaluation"]["clarity_assessment"].lower()
    assert data["clarification"]["needs_clarification"] is True
    assert "[CHATBOT_USE_CASE_AND_DOMAIN]" in data["improved_prompt"]
    assert "[TARGET_LATENCY_MS]" in data["improved_prompt"]
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_ecommerce_react_node_preserves_stack_and_states_assumptions():
    """Prompt 3: 'Build an e-commerce website using React and Node.js.'"""
    prompt = "Build an e-commerce website using React and Node.js."
    resp = client.post("/api/improve", json={
        "prompt": prompt,
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "ecommerce_website"
    assert data["clarification"]["needs_clarification"] is False
    assert len(data["clarification"]["assumptions"]) >= 2
    assert "React" in data["improved_prompt"] and "Node.js" in data["improved_prompt"]
    assert "[PAYMENT_GATEWAY]" in data["improved_prompt"]
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_hospital_spring_boot_preserves_stack_and_adds_rbac_and_junit():
    """Prompt 4: 'Develop a hospital management system using Java Spring Boot.'"""
    prompt = "Develop a hospital management system using Java Spring Boot."
    resp = client.post("/api/improve", json={
        "prompt": prompt,
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "enterprise_system"
    assert data["clarification"]["needs_clarification"] is False
    assert "Java" in data["improved_prompt"] and "Spring Boot" in data["improved_prompt"]
    assert "RBAC" in data["improved_prompt"]
    assert "JUnit 5" in data["improved_prompt"]
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_portfolio_dark_mode_preserves_theme_and_adapts_sections():
    """Prompt 5: 'Create a personal portfolio website with dark mode.'"""
    prompt = "Create a personal portfolio website with dark mode."
    resp = client.post("/api/improve", json={
        "prompt": prompt,
        "category": "coding",
        "mode": "rule"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["detected_intent"] == "portfolio_website"
    assert data["clarification"]["needs_clarification"] is False
    assert "Dark mode theme" in data["improved_prompt"]
    assert "[PORTFOLIO_SECTIONS]" in data["improved_prompt"]
    assert "WCAG" in data["improved_prompt"]
    assert data["improved_evaluation"]["overall_score"] > data["original_evaluation"]["overall_score"]


def test_five_prompts_produce_distinct_tailored_outputs():
    prompts = [
        "Create a website for my business.",
        "Make an AI chatbot that is fast and smart.",
        "Build an e-commerce website using React and Node.js.",
        "Develop a hospital management system using Java Spring Boot.",
        "Create a personal portfolio website with dark mode.",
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
