import re
from typing import Dict, Any, List, Tuple
from app.improvement.templates import (
    CATEGORY_ROLES,
    CATEGORY_FORMATS,
    NO_FABRICATION_CONSTRAINT,
)
from app.evaluation.scorer import evaluate_prompt
from app.evaluation.diff import compute_diff


def normalize_task_text(prompt: str) -> str:
    """
    Normalizes task text per Appendix D.1:
    - trim, collapse whitespace, capitalize first letter, ensure terminal punctuation.
    - Never rewrites the user's words beyond this.
    """
    trimmed = " ".join(prompt.strip().split())
    if not trimmed:
        return ""
    # Capitalize first character
    capitalized = trimmed[0].upper() + trimmed[1:] if len(trimmed) > 1 else trimmed[0].upper()
    # Terminal punctuation
    if not re.search(r"[.!?]$", capitalized):
        capitalized += "."
    return capitalized


def extract_placeholders(text: str) -> List[str]:
    """Extracts all [UPPERCASE_WITH_UNDERSCORES] placeholders in order of appearance."""
    matches = re.findall(r"\[[A-Z0-9_]+\]", text)
    # Deduplicate while preserving order
    seen = set()
    result = []
    for m in matches:
        if m not in seen:
            seen.add(m)
            result.append(m)
    return result


def improve_prompt_rule_based(
    prompt: str,
    category: str = "general",
    orig_eval: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Deterministic rule-based prompt improvement engine implementing Appendix D.1.
    """
    if orig_eval is None:
        orig_eval = evaluate_prompt(prompt, category=category)

    normalized_task = normalize_task_text(prompt)
    changes: List[Dict[str, str]] = []
    sections: List[str] = []

    # Check existing parameter results
    clarity_res = orig_eval["scores"]["clarity"]
    spec_res = orig_eval["scores"]["specificity"]
    ctx_res = orig_eval["scores"]["context"]
    const_res = orig_eval["scores"]["constraints"]
    out_res = orig_eval["scores"]["output_format"]
    conflicts = orig_eval.get("conflicts", [])

    # 1. Role (if no role detected and not Image Generation)
    matched_role_ids = [s["id"] for s in ctx_res["matched"]]
    role_name = CATEGORY_ROLES.get(category)
    if role_name and "role_persona" not in matched_role_ids:
        role_text = f"Act as {role_name}."
        sections.append(role_text)
        changes.append({
            "type": "added_role",
            "description": "Added a role (suggested default – edit if needed)."
        })

    # 2. Task (Always present with normalized original wording)
    sections.append(f"Task: {normalized_task}")

    # Check for dangling reference in original prompt
    clarity_missed_ids = [s["id"] for s in clarity_res["missed"]]
    if "dangling_reference" in clarity_missed_ids:
        sections.append("Input:\n[PASTE_THE_TEXT_OR_CODE_HERE]")
        changes.append({
            "type": "added_placeholder",
            "description": "Added [PASTE_THE_TEXT_OR_CODE_HERE] – insert the material to be improved."
        })

    # 3. Context & Audience (if Context < 70 or Specificity < 70)
    context_lines = []
    if ctx_res["score"] < 70:
        context_lines.append("Context: [WHO_YOU_ARE_AND_WHY_YOU_NEED_THIS]")
        changes.append({
            "type": "added_placeholder",
            "description": "Added [WHO_YOU_ARE_AND_WHY_YOU_NEED_THIS] – provide background context."
        })

    # Audience
    has_audience = "audience_stated" in [s["id"] for s in spec_res["matched"]]
    if not has_audience and category != "image_generation":
        context_lines.append("Audience: [TARGET_AUDIENCE]")
        changes.append({
            "type": "added_placeholder",
            "description": "Added [TARGET_AUDIENCE] – fill in who this is for."
        })

    if context_lines:
        sections.append("\n".join(context_lines))

    # 4. Requirements (if Constraints < 70)
    req_lines = []
    if const_res["score"] < 70:
        if category == "coding":
            req_lines.append("- Language & Version: [LANGUAGE_AND_VERSION]")
            req_lines.append("- Testing: [TEST_FRAMEWORK_OR_CASES]")
            changes.append({
                "type": "added_placeholder",
                "description": "Added [LANGUAGE_AND_VERSION] and [TEST_FRAMEWORK_OR_CASES] requirements."
            })
        elif category != "image_generation":
            req_lines.append("- Tone: [TONE]")
            req_lines.append("- Length: [WORD_COUNT] words")
            changes.append({
                "type": "added_placeholder",
                "description": "Added [TONE] and [WORD_COUNT] requirements."
            })

        # Add safe default anti-hallucination constraint (omit for Image Generation)
        if category != "image_generation":
            req_lines.append(f"- {NO_FABRICATION_CONSTRAINT}")
            changes.append({
                "type": "added_constraint",
                "description": "Added a constraint against invented facts (suggested default – edit if needed)."
            })

    if req_lines:
        sections.append("Requirements:\n" + "\n".join(req_lines))

    # 5. Output Format (if Output Format < 70)
    if out_res["score"] < 70:
        cat_format = CATEGORY_FORMATS.get(category, CATEGORY_FORMATS["general"])
        sections.append(f"Output format: {cat_format}")
        changes.append({
            "type": "added_output_format",
            "description": "Added output structure (suggested default – edit if needed)."
        })

    # 6. Conflicts: Do NOT auto-resolve; report visibly in changes
    for c in conflicts:
        changes.append({
            "type": "conflict_warning",
            "description": f"Conflict detected: {c['description']} – please decide which instruction to keep."
        })

    improved_prompt = "\n\n".join(sections)
    placeholders = extract_placeholders(improved_prompt)

    # Re-evaluate improved prompt: placeholders earn no points
    clean_for_scoring = re.sub(r"\[[A-Z0-9_]+\]", "", improved_prompt)
    improved_eval = evaluate_prompt(clean_for_scoring, category=category)

    # Word-level diff
    diff_segments = compute_diff(prompt, improved_prompt)

    return {
        "improved_prompt": improved_prompt,
        "changes": changes,
        "placeholders": placeholders,
        "diff": diff_segments,
        "original_evaluation": orig_eval,
        "improved_evaluation": improved_eval,
    }
