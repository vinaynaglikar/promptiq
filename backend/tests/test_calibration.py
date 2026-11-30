import pytest
from app.evaluation.scorer import evaluate_prompt
from app.evaluation.conflicts import detect_conflicts


def test_calibration_prompt_1_general():
    """Prompt 1: write code | Category: general | Overall: 5-15 | Clarity <= 45; Context, Constraints, Output Format = 0"""
    prompt = "write code"
    res = evaluate_prompt(prompt, category="general")
    assert 5 <= res["overall_score"] <= 15, f"Prompt 1 overall score {res['overall_score']} not in 5-15"
    assert res["scores"]["clarity"]["score"] <= 45, f"Prompt 1 clarity {res['scores']['clarity']['score']} > 45"
    assert res["scores"]["context"]["score"] == 0, f"Prompt 1 context != 0"
    assert res["scores"]["constraints"]["score"] == 0, f"Prompt 1 constraints != 0"
    assert res["scores"]["output_format"]["score"] == 0, f"Prompt 1 output_format != 0"


def test_calibration_prompt_2_general():
    """Prompt 2: Make it better. | Category: general | Overall: 0-12 | Dangling-reference penalty applied; vague word flagged"""
    prompt = "Make it better."
    res = evaluate_prompt(prompt, category="general")
    assert 0 <= res["overall_score"] <= 12, f"Prompt 2 overall score {res['overall_score']} not in 0-12"
    # Verify dangling reference penalty
    clarity_missed_ids = [s["id"] for s in res["scores"]["clarity"]["missed"]]
    assert "dangling_reference" in clarity_missed_ids or any("dangling" in s["label"].lower() for s in res["scores"]["clarity"]["missed"])


def test_calibration_prompt_3_content_writing():
    """Prompt 3: Write a blog post about healthy eating. | Content Writing | Overall: 20-32 | Clarity >= 85, Specificity = 10, Constraints = 0, Output Format = 0"""
    prompt = "Write a blog post about healthy eating."
    res = evaluate_prompt(prompt, category="content_writing")
    assert 20 <= res["overall_score"] <= 32, f"Prompt 3 overall score {res['overall_score']} not in 20-32"
    assert res["scores"]["clarity"]["score"] >= 85, f"Prompt 3 clarity {res['scores']['clarity']['score']} < 85"
    assert res["scores"]["specificity"]["score"] == 10, f"Prompt 3 specificity {res['scores']['specificity']['score']} != 10"
    assert res["scores"]["constraints"]["score"] == 0, f"Prompt 3 constraints {res['scores']['constraints']['score']} != 0"
    assert res["scores"]["output_format"]["score"] == 0, f"Prompt 3 output format {res['scores']['output_format']['score']} != 0"


def test_calibration_prompt_4_coding():
    """Prompt 4: Senior Python developer ISBN-13 validator | Coding | Overall: 78-90 | Every parameter >= 70; no conflicts"""
    prompt = (
        "Act as a senior Python developer. I am building a REST API for a small bookstore using FastAPI and SQLite, "
        "and I need a function that validates ISBN-13 numbers so that bad data never reaches the database. "
        "Write the function with type hints and docstrings, include 5 unit tests using pytest, and do not use external libraries. "
        "Keep the code under 60 lines. Return the answer as a single Python code block followed by a bulleted explanation of at most 3 points."
    )
    res = evaluate_prompt(prompt, category="coding")
    assert 78 <= res["overall_score"] <= 90, f"Prompt 4 overall score {res['overall_score']} not in 78-90"
    for param in ["clarity", "specificity", "context", "constraints", "output_format"]:
        score = res["scores"][param]["score"]
        assert score >= 70, f"Prompt 4 parameter {param} score {score} < 70"
    assert len(res["conflicts"]) == 0, f"Prompt 4 has unexpected conflicts: {res['conflicts']}"


def test_calibration_prompt_5_conflicts():
    """Prompt 5: Short vs detailed, numeric, formal vs casual | General | Overall: 25-45 | >= 3 conflicts, Clarity penalty -40"""
    prompt = "Write a very short and extremely detailed summary of the article, in under 50 words but at least 500 words, in a formal and casual tone."
    res = evaluate_prompt(prompt, category="general")
    assert 25 <= res["overall_score"] <= 45, f"Prompt 5 overall score {res['overall_score']} not in 25-45"
    assert len(res["conflicts"]) >= 3, f"Prompt 5 detected {len(res['conflicts'])} conflicts, expected >= 3"
    # Check clarity penalty applied
    missed_labels = [s["label"] for s in res["scores"]["clarity"]["missed"]]
    assert any("Conflicting instructions" in l for l in missed_labels)


def test_calibration_prompt_6_image_generation():
    """Prompt 6: Cozy cabin in snowy pine forest... | Image Generation | Overall: 50-70 | Clarity >= 90; Output Format >= 40; Constraints >= 50"""
    prompt = (
        "A cozy cabin in a snowy pine forest at dusk, warm light glowing from the windows, "
        "cinematic wide-angle shot, soft volumetric fog, muted blue and orange color palette, "
        "highly detailed, 16:9, no text, no people."
    )
    res = evaluate_prompt(prompt, category="image_generation")
    assert 50 <= res["overall_score"] <= 70, f"Prompt 6 overall score {res['overall_score']} not in 50-70"
    assert res["scores"]["clarity"]["score"] >= 90, f"Prompt 6 clarity {res['scores']['clarity']['score']} < 90"
    assert res["scores"]["output_format"]["score"] >= 40, f"Prompt 6 output format {res['scores']['output_format']['score']} < 40"
    assert res["scores"]["constraints"]["score"] >= 50, f"Prompt 6 constraints {res['scores']['constraints']['score']} < 50"


def test_calibration_prompt_7_education():
    """Prompt 7: Explain photosynthesis to a 10-year-old... | Education | Overall: 40-65 | Audience, length, example, format detected; no Context role"""
    prompt = "Explain photosynthesis to a 10-year-old in under 150 words using a simple analogy, as a short story."
    res = evaluate_prompt(prompt, category="education")
    assert 40 <= res["overall_score"] <= 65, f"Prompt 7 overall score {res['overall_score']} not in 40-65"
    # No context role
    context_matched_ids = [s["id"] for s in res["scores"]["context"]["matched"]]
    assert "role_persona" not in context_matched_ids


def test_calibration_prompt_8_research():
    """Prompt 8: Summarize recent research on intermittent fasting. | Research | Overall: 15-35 | Missing time period/sources suggestion; Constraints = 0"""
    prompt = "Summarize recent research on intermittent fasting."
    res = evaluate_prompt(prompt, category="research")
    assert 15 <= res["overall_score"] <= 35, f"Prompt 8 overall score {res['overall_score']} not in 15-35"
    assert res["scores"]["constraints"]["score"] == 0, f"Prompt 8 constraints != 0"


def test_calibration_prompt_9_general_repetition():
    """Prompt 9: 5000 x 'a' | General | Overall: 0-20 | Does not crash"""
    prompt = "a " * 2500  # 5000 chars
    res = evaluate_prompt(prompt, category="general")
    assert 0 <= res["overall_score"] <= 20, f"Prompt 9 overall score {res['overall_score']} not in 0-20"


def test_determinism():
    """Determinism check: same input scored 10 times returns identical results."""
    prompt = "Write an essay about renewable energy."
    first = evaluate_prompt(prompt, category="general")
    for _ in range(9):
        subsequent = evaluate_prompt(prompt, category="general")
        assert first == subsequent


def test_arithmetic():
    """Arithmetic check: overall score equals the weighted sum of parameter scores."""
    prompt = "Explain quantum computing simply in 200 words."
    res = evaluate_prompt(prompt, category="general")
    expected = int(
        res["scores"]["clarity"]["score"] * 0.25
        + res["scores"]["specificity"]["score"] * 0.20
        + res["scores"]["context"]["score"] * 0.20
        + res["scores"]["constraints"]["score"] * 0.15
        + res["scores"]["output_format"]["score"] * 0.20
        + 0.5
    )
    expected = max(0, min(100, expected))
    assert res["overall_score"] == expected
