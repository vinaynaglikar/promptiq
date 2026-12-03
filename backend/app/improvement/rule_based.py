import re
from typing import Dict, Any, List, Tuple
from app.improvement.templates import (
    CATEGORY_ROLES,
    CATEGORY_FORMATS,
    NO_FABRICATION_CONSTRAINT,
    TARGET_MODEL_LABELS,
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


def _format_sections(
    blocks: List[Tuple[str, str]],
    target_model: str,
) -> str:
    """Formats logical prompt blocks according to the selected target AI model."""
    if target_model == "claude":
        tag_map = {
            "role": "role",
            "task": "task",
            "input": "input",
            "context": "context",
            "constraints": "constraints",
            "output_format": "output_format",
        }
        return "\n\n".join(
            f"<{tag_map[key]}>\n{body}\n</{tag_map[key]}>"
            for key, body in blocks
        )

    if target_model == "chatgpt":
        heading_map = {
            "role": "### Role",
            "task": "### Task",
            "input": "### Input",
            "context": "### Context",
            "constraints": "### Constraints",
            "output_format": "### Output Format",
        }
        return "\n\n".join(f"{heading_map[key]}\n{body}" for key, body in blocks)

    if target_model == "gemini":
        order = {"role": 0, "context": 1, "input": 2, "task": 3, "constraints": 4, "output_format": 5}
        ordered = sorted(blocks, key=lambda item: order.get(item[0], 99))
        blocks = ordered

    rendered: List[str] = []
    for key, body in blocks:
        if key == "role":
            rendered.append(body)
        elif key == "task":
            if target_model == "reasoning":
                rendered.append(f"Goal: {body}")
            elif target_model == "image":
                rendered.append(f"Subject & scene: {body}")
            else:
                rendered.append(f"Task: {body}")
        elif key == "input":
            rendered.append(f"Input:\n{body}")
        elif key == "context":
            rendered.append(body)
        elif key == "constraints":
            label = "Constraints" if target_model in {"reasoning", "gemini"} else (
                "Visual details" if target_model == "image" else "Requirements"
            )
            rendered.append(f"{label}:\n{body}")
        elif key == "output_format":
            rendered.append(f"Output format: {body}")
    return "\n\n".join(rendered)


def improve_prompt_rule_based(
    prompt: str,
    category: str = "general",
    orig_eval: Dict[str, Any] = None,
    target_model: str = "general",
) -> Dict[str, Any]:
    """
    Deterministic rule-based prompt improvement engine implementing Appendix D.1,
    optionally formatted for a specific target AI model.
    """
    if orig_eval is None:
        orig_eval = evaluate_prompt(prompt, category=category, target_model=target_model)

    normalized_task = normalize_task_text(prompt)
    changes: List[Dict[str, str]] = []
    blocks: List[Tuple[str, str]] = []

    # Check existing parameter results
    clarity_res = orig_eval["scores"]["clarity"]
    spec_res = orig_eval["scores"]["specificity"]
    ctx_res = orig_eval["scores"]["context"]
    const_res = orig_eval["scores"]["constraints"]
    out_res = orig_eval["scores"]["output_format"]
    conflicts = orig_eval.get("conflicts", [])

    is_image_mode = category == "image_generation" or target_model == "image"

    # 1. Role (if no role detected and not Image Generation / Reasoning)
    matched_role_ids = [s["id"] for s in ctx_res["matched"]]
    role_name = CATEGORY_ROLES.get(category)
    if role_name and "role_persona" not in matched_role_ids and not is_image_mode:
        if target_model == "reasoning":
            changes.append({
                "type": "target_model_style",
                "description": "Omitted persona framing because reasoning models perform better with direct task framing."
            })
        else:
            blocks.append(("role", f"Act as {role_name}."))
            changes.append({
                "type": "added_role",
                "description": "Added a role (suggested default – edit if needed)."
            })

    # 2. Task (Always present with normalized original wording)
    blocks.append(("task", normalized_task))

    # Check for dangling reference in original prompt
    clarity_missed_ids = [s["id"] for s in clarity_res["missed"]]
    if "dangling_reference" in clarity_missed_ids:
        blocks.append(("input", "[PASTE_THE_TEXT_OR_CODE_HERE]"))
        changes.append({
            "type": "added_placeholder",
            "description": "Added [PASTE_THE_TEXT_OR_CODE_HERE] – insert the material to be improved."
        })

    # 3. Context & Audience (if Context < 70 or Specificity < 70)
    context_lines = []
    if ctx_res["score"] < 70 and target_model != "image":
        context_lines.append("Context: [WHO_YOU_ARE_AND_WHY_YOU_NEED_THIS]")
        changes.append({
            "type": "added_placeholder",
            "description": "Added [WHO_YOU_ARE_AND_WHY_YOU_NEED_THIS] – provide background context."
        })

    # Audience
    has_audience = "audience_stated" in [s["id"] for s in spec_res["matched"]]
    if not has_audience and not is_image_mode:
        context_lines.append("Audience: [TARGET_AUDIENCE]")
        changes.append({
            "type": "added_placeholder",
            "description": "Added [TARGET_AUDIENCE] – fill in who this is for."
        })

    if context_lines:
        blocks.append(("context", "\n".join(context_lines)))

    # 4. Requirements (if Constraints < 70)
    req_lines = []
    if const_res["score"] < 70:
        if target_model == "image":
            req_lines.append("- Style & medium: [ART_STYLE_OR_MEDIUM]")
            req_lines.append("- Lighting & composition: [LIGHTING_AND_COMPOSITION]")
            req_lines.append("- Avoid: [NEGATIVE_CONSTRAINTS]")
            changes.append({
                "type": "added_placeholder",
                "description": "Added [ART_STYLE_OR_MEDIUM], [LIGHTING_AND_COMPOSITION], and [NEGATIVE_CONSTRAINTS] for image generation."
            })
        elif category == "coding":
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
        if not is_image_mode:
            req_lines.append(f"- {NO_FABRICATION_CONSTRAINT}")
            changes.append({
                "type": "added_constraint",
                "description": "Added a constraint against invented facts (suggested default – edit if needed)."
            })

    if req_lines:
        blocks.append(("constraints", "\n".join(req_lines)))

    # 5. Output Format (if Output Format < 70)
    if out_res["score"] < 70:
        fmt_key = "image_generation" if target_model == "image" else category
        cat_format = CATEGORY_FORMATS.get(fmt_key, CATEGORY_FORMATS["general"])
        blocks.append(("output_format", cat_format))
        changes.append({
            "type": "added_output_format",
            "description": "Added output structure (suggested default – edit if needed)."
        })

    if target_model != "general":
        target_label = TARGET_MODEL_LABELS.get(target_model, target_model)
        changes.append({
            "type": "target_model_style",
            "description": f"Formatted prompt structure for {target_label}."
        })

    # 6. Conflicts: Do NOT auto-resolve; report visibly in changes
    for c in conflicts:
        changes.append({
            "type": "conflict_warning",
            "description": f"Conflict detected: {c['description']} – please decide which instruction to keep."
        })

    improved_prompt = _format_sections(blocks, target_model)
    placeholders = extract_placeholders(improved_prompt)

    # Re-evaluate improved prompt: placeholders earn no points
    clean_for_scoring = re.sub(r"\[[A-Z0-9_]+\]", "", improved_prompt)
    improved_eval = evaluate_prompt(clean_for_scoring, category=category, target_model=target_model)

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
