#!/usr/bin/env python3
"""
Portable PromptIQ CLI for evaluating and improving prompts offline.

When run inside the PromptIQ repository, delegates directly to backend/app's
deterministic evaluation and rule-based improvement modules. When distributed
standalone (e.g., via ZIP or installed globally in ~/.claude/skills/promptiq),
uses the embedded pure-stdlib fallback engine with zero external dependencies.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VALID_CATEGORIES = (
    "general",
    "coding",
    "content_writing",
    "education",
    "research",
    "image_generation",
)

VALID_TARGET_MODELS = (
    "general",
    "chatgpt",
    "claude",
    "gemini",
    "reasoning",
    "image",
)

DISCLAIMER_EVAL = (
    "PromptIQ scores are heuristic estimates based on transparent rules about how a prompt is written. "
    "They are not an objective measurement of how well an AI will respond."
)

DISCLAIMER_IMPROVE = (
    "A higher score means the prompt is more clearly structured, not that it is guaranteed "
    "to produce a better response. Test the improved prompt with your AI tool to see the real difference."
)


def _find_repo_backend() -> Optional[Path]:
    """Walks ancestor directories to locate PromptIQ's backend/app if present."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "backend" / "app" / "evaluation" / "scorer.py"
        if candidate.is_file():
            return parent / "backend"
    return None


def _load_repo_engine() -> Optional[Tuple[Any, Any]]:
    backend_dir = _find_repo_backend()
    if not backend_dir:
        return None
    backend_str = str(backend_dir)
    if backend_str not in sys.path:
        sys.path.insert(0, backend_str)
    try:
        from app.evaluation.scorer import evaluate_prompt  # type: ignore
        from app.improvement.rule_based import improve_prompt_rule_based  # type: ignore

        return evaluate_prompt, improve_prompt_rule_based
    except Exception:
        return None


# --- Portable stdlib fallback engine (used only when backend/ is absent) ---

WEIGHTS = {
    "clarity": 0.25,
    "specificity": 0.20,
    "context": 0.20,
    "constraints": 0.15,
    "output_format": 0.20,
}

IMPERATIVE_VERBS = (
    "write", "create", "explain", "generate", "summarize", "build", "analyze",
    "compare", "list", "translate", "fix", "debug", "design", "describe",
    "plan", "draft", "review", "convert", "calculate",
)

VAGUE_WORDS = (
    "something", "stuff", "things", "thing", "good", "nice", "better",
    "best", "some", "etc", "whatever", "anything", "somehow", "kind of", "sort of",
)

CATEGORY_ROLES = {
    "coding": "an experienced software engineer",
    "content_writing": "an experienced content writer",
    "education": "an experienced teacher",
    "research": "a careful research assistant",
    "general": "a knowledgeable assistant",
    "image_generation": None,
}

CATEGORY_FORMATS = {
    "general": "Respond in clear, well-organized paragraphs, or use bullet points where helpful.",
    "coding": "Provide the code in a single fenced code block, followed by a brief explanation of how it works.",
    "content_writing": "Structure the piece with a title, an introduction, clearly headed sections, and a conclusion.",
    "education": "Organize as: overview, step-by-step explanation, worked example, and a short practice question.",
    "research": "Organize as: summary, key findings (bulleted), limitations, and a list of sources. Do not fabricate sources; state uncertainty.",
    "image_generation": "Output a single descriptive image prompt on one line, comma-separated, ending with aspect ratio.",
}


def _score_label(score: int) -> str:
    if score < 30:
        return "Weak"
    if score < 50:
        return "Needs Work"
    if score < 70:
        return "Fair"
    if score < 85:
        return "Good"
    return "Excellent"


def _detect_conflicts_fallback(prompt: str) -> List[Dict[str, Any]]:
    text = prompt.lower()
    conflicts: List[Dict[str, Any]] = []
    short = re.findall(r"\b(short|brief|concise)\b", text)
    detailed = re.findall(r"\b(detailed|comprehensive|in-depth|exhaustive)\b", text)
    if short and detailed:
        conflicts.append({
            "type": "length_conflict",
            "description": "Contradictory length constraints: requested both concise and detailed content.",
            "evidence": [short[0], detailed[0]],
        })
    formal = re.findall(r"\b(formal)\b", text)
    casual = re.findall(r"\b(casual|informal|slangy)\b", text)
    if formal and casual:
        conflicts.append({
            "type": "tone_conflict",
            "description": "Contradictory tone instructions: requested both formal and casual styles.",
            "evidence": [formal[0], casual[0]],
        })
    max_p = re.findall(r"\b(?:under|less than|at most|no more than)\s+(\d+)\s+([a-zA-Z]+)\b", text)
    min_p = re.findall(r"\b(?:at least|minimum|more than)\s+(\d+)\s+([a-zA-Z]+)\b", text)
    for mv, mu in max_p:
        for nv, nu in min_p:
            if mu.rstrip("s") == nu.rstrip("s") and int(mv) < int(nv):
                conflicts.append({
                    "type": "numeric_conflict",
                    "description": f"Numeric impossibility: maximum of {mv} {mu} is less than minimum of {nv} {nu}.",
                    "evidence": [f"under {mv} {mu}", f"at least {nv} {nu}"],
                })
    return conflicts


def _target_notices_fallback(trimmed: str, category: str, target_model: str, has_role: bool, out_score: int) -> List[str]:
    if target_model == "general":
        return []
    notices: List[str] = []
    lower = trimmed.lower()
    wc = len(trimmed.split())
    if target_model == "claude" and wc >= 50 and not re.search(r"<[a-zA-Z_][a-zA-Z0-9_-]*>", trimmed):
        notices.append("Claude responds well when instructions, context, and input data are separated with XML tags (e.g., <context>, <task>).")
    elif target_model == "chatgpt" and wc >= 50 and not re.search(r"(^|\n)\s*(#{1,6}\s|[-*]\s|\d+\.\s)", trimmed):
        notices.append("For ChatGPT, structuring multi-part instructions with Markdown headings or bulleted constraints improves adherence.")
    elif target_model == "gemini" and wc >= 50 and out_score < 50:
        notices.append("For Gemini, place background context before the core task and specify an explicit output schema at the end.")
    elif target_model == "reasoning" and (has_role or re.search(r"\b(step[\s-]by[\s-]step|chain[\s-]of[\s-]thought|think carefully)\b", lower)):
        notices.append("Reasoning models (o1/o3/R1) perform best with a concise goal, hard constraints, and output schema—avoid heavy persona padding or explicit 'think step-by-step' instructions.")
    elif target_model == "image" and re.search(r"\b(act as|please|could you|can you|write me)\b", lower):
        notices.append("Image AI models (Midjourney/Flux) respond best to direct comma-separated visual descriptors, style, lighting, and aspect ratio rather than conversational requests.")
    return notices


def _evaluate_fallback(prompt: str, category: str = "general", target_model: str = "general") -> Dict[str, Any]:
    trimmed = prompt.strip()
    lower = trimmed.lower()
    words = trimmed.split()
    wc = len(words)
    conflicts = _detect_conflicts_fallback(trimmed)

    has_verb = any(re.search(r"\b" + re.escape(v) + r"\b", lower) for v in IMPERATIVE_VERBS)
    vague_count = sum(len(re.findall(r"\b" + re.escape(vw) + r"\b", lower)) for vw in VAGUE_WORDS)
    dangling = bool(re.match(r"^(it|this|that|these|those)\b", trimmed, re.I) or re.match(r"^(make|fix|improve|change|do|rewrite)\s+(it|this|that|these|those)\b", trimmed, re.I))

    clarity = 0
    if has_verb:
        clarity += 25
    clarity += 15  # focused default
    clarity += 20 if wc >= 10 else (10 if wc >= 5 else 0)
    if wc >= 6 or re.search(r"[.!?]\s*$", trimmed):
        clarity += 10
    if wc >= 5 and vague_count == 0:
        clarity += 15
    elif wc >= 5 and vague_count == 1:
        clarity += 8
    if wc >= 3:
        clarity += 15
    if dangling:
        clarity -= 15
    clarity = max(0, min(100, clarity - min(len(conflicts) * 20, 40)))

    digits_or_caps = len(re.findall(r"\b\d+\b", trimmed)) + len(re.findall(r"(?<=[a-z0-9,;]\s)([A-Z][a-zA-Z0-9_-]+)", trimmed))
    has_audience = bool(re.search(r"\b(for beginners|for students|for developers|audience:|to a \d+-year-old)\b", lower))
    has_scope = bool(re.search(r"\b(detailed|in-depth|brief|step-by-step|concise|under \d+|at least \d+)\b", lower))
    has_example = bool(re.search(r"\b(for example|e\.g\.|such as|like this|analogy)\b", lower))
    specificity = (30 if wc >= 60 else 20 if wc >= 25 else 10 if wc >= 10 else 0)
    specificity += (20 if digits_or_caps >= 3 else 10 if digits_or_caps >= 1 else 0)
    specificity += (15 if has_audience else 0) + (15 if has_scope else 0) + (10 if has_example else 0)
    specificity = min(100, specificity)

    has_role = category != "image_generation" and bool(re.search(r"\b(act as|you are an?|role:|persona:)\b", lower))
    has_bg = bool(re.search(r"\b(i am|i'm working on|my project|background:|context:|currently)\b", lower))
    has_goal = bool(re.search(r"\b(so that|in order to|the goal is|purpose)\b", lower))
    has_platform = bool(re.search(r"\b(for a blog|for a rest api|for an app|for production)\b", lower))
    has_input = bool(re.search(r"```[\s\S]*?```|\"[^\"]{2,}\"|\binput material:\b", lower))
    context = min(100, (20 if has_role else 0) + (25 if has_bg else 0) + (20 if has_goal else 0) + (15 if has_platform else 0) + (20 if has_input else 0))

    has_len = bool(re.search(r"\b(under|at least|at most)\s+\d+\s+(?:words|lines|paragraphs)|\b(short|concise|brief)\b", lower))
    has_tone = bool(re.search(r"\b(formal|casual|professional|friendly|technical|concise|academic)\b", lower))
    has_inc = bool(re.search(r"\b(must include|should include|include|type hints|unit tests)\b", lower))
    has_exc = bool(re.search(r"\b(do not|don't|avoid|without|never|no text|no people)\b", lower))
    has_tech = bool(re.search(r"\b(python|fastapi|sqlite|pytest|react|typescript|sql|docker|16:9|4k)\b", lower))
    constraints = min(100, (25 if has_len else 0) + (20 if has_tone else 0) + (20 if has_inc else 0) + (20 if has_exc else 0) + (15 if has_tech else 0))

    has_fmt = bool(re.search(r"\b(json|csv|markdown|table|bullet points|code block|paragraphs?|16:9|4k|photo|illustration)\b", lower))
    has_struct = bool(re.search(r"\b(sections|headings|title|introduction|conclusion|columns)\b", lower))
    has_qty = bool(re.search(r"\b\d+\s+(?:bullet points|points|items|steps|paragraphs|tests)\b", lower))
    has_ord = bool(re.search(r"\b(first|then|followed by|step 1|finally)\b", lower))
    output_format = min(100, (40 if has_fmt else 0) + (25 if has_struct else 0) + (15 if has_qty else 0) + (20 if has_ord else 0))

    overall = max(0, min(100, int(
        clarity * 0.25 + specificity * 0.20 + context * 0.20 + constraints * 0.15 + output_format * 0.20 + 0.5
    )))

    def _sig_block(val: int, w: float, missed_msg: str) -> Dict[str, Any]:
        return {
            "score": val,
            "weight": w,
            "matched": [{"id": "rule_score", "label": f"Score {val}/100", "points": val, "max_points": 100}] if val >= 50 else [],
            "missed": [{"id": "improve_dim", "label": missed_msg, "points": 0, "max_points": 100 - val}] if val < 70 else [],
        }

    scores = {
        "clarity": _sig_block(clarity, 0.25, "Use a clear action verb and avoid vague or dangling words"),
        "specificity": _sig_block(specificity, 0.20, "Add concrete specifics, audience, and scope"),
        "context": _sig_block(context, 0.20, "Add role, background context, and goal"),
        "constraints": _sig_block(constraints, 0.15, "Add length, tone, inclusion/exclusion, or technical constraints"),
        "output_format": _sig_block(output_format, 0.20, "Specify explicit output format and structure"),
    }
    strengths = [f"Strong {k.replace('_', ' ')} ({v['score']}/100)" for k, v in scores.items() if v["score"] >= 70]
    weaknesses = [f"Low {k.replace('_', ' ')} ({v['score']}/100)" for k, v in scores.items() if v["score"] < 50]
    suggestions = [v["missed"][0]["label"] for v in scores.values() if v["missed"]][:5]
    notices = _target_notices_fallback(trimmed, category, target_model, has_role, output_format)

    return {
        "overall_score": overall,
        "label": _score_label(overall),
        "scores": scores,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
        "conflicts": conflicts,
        "notices": notices,
        "disclaimer": DISCLAIMER_EVAL,
    }


def _improve_fallback(prompt: str, category: str = "general", target_model: str = "general") -> Dict[str, Any]:
    orig = _evaluate_fallback(prompt, category, target_model)
    norm = " ".join(prompt.strip().split())
    norm = (norm[0].upper() + norm[1:]) if norm else ""
    if norm and not re.search(r"[.!?]$", norm):
        norm += "."

    is_img = category == "image_generation" or target_model == "image"
    blocks: List[Tuple[str, str]] = []
    changes: List[Dict[str, str]] = []

    role = CATEGORY_ROLES.get(category)
    if role and not is_img and orig["scores"]["context"]["score"] < 70:
        if target_model == "reasoning":
            changes.append({"type": "target_model_style", "description": "Omitted persona framing because reasoning models perform better with direct task framing."})
        else:
            blocks.append(("role", f"Act as {role}."))
            changes.append({"type": "added_role", "description": "Added a role (suggested default – edit if needed)."})

    blocks.append(("task", norm))
    if re.match(r"^(make|fix|improve|it|this|that)\b", prompt.strip(), re.I):
        blocks.append(("input", "[PASTE_THE_TEXT_OR_CODE_HERE]"))
        changes.append({"type": "added_placeholder", "description": "Added [PASTE_THE_TEXT_OR_CODE_HERE] – insert reference material."})

    if orig["scores"]["context"]["score"] < 70 and target_model != "image":
        ctx_lines = ["Context: [WHO_YOU_ARE_AND_WHY_YOU_NEED_THIS]"]
        if not is_img:
            ctx_lines.append("Audience: [TARGET_AUDIENCE]")
        blocks.append(("context", "\n".join(ctx_lines)))
        changes.append({"type": "added_placeholder", "description": "Added context and audience placeholders."})

    if orig["scores"]["constraints"]["score"] < 70:
        if target_model == "image":
            req = ["- Style & medium: [ART_STYLE_OR_MEDIUM]", "- Lighting & composition: [LIGHTING_AND_COMPOSITION]", "- Avoid: [NEGATIVE_CONSTRAINTS]"]
        elif category == "coding":
            req = ["- Language & Version: [LANGUAGE_AND_VERSION]", "- Testing: [TEST_FRAMEWORK_OR_CASES]", "- Do not invent facts, statistics, or sources; say so if you are unsure."]
        else:
            req = ["- Tone: [TONE]", "- Length: [WORD_COUNT] words", "- Do not invent facts, statistics, or sources; say so if you are unsure."]
        blocks.append(("constraints", "\n".join(req)))
        changes.append({"type": "added_constraint", "description": "Added requirements and safe anti-hallucination constraints."})

    if orig["scores"]["output_format"]["score"] < 70:
        fmt_key = "image_generation" if target_model == "image" else category
        blocks.append(("output_format", CATEGORY_FORMATS.get(fmt_key, CATEGORY_FORMATS["general"])))
        changes.append({"type": "added_output_format", "description": "Added output structure."})

    for c in orig["conflicts"]:
        changes.append({"type": "conflict_warning", "description": f"Conflict detected: {c['description']} – please decide which instruction to keep."})

    if target_model == "claude":
        improved = "\n\n".join(f"<{k}>\n{v}\n</{k}>" for k, v in blocks)
    elif target_model == "chatgpt":
        heads = {"role": "### Role", "task": "### Task", "input": "### Input", "context": "### Context", "constraints": "### Constraints", "output_format": "### Output Format"}
        improved = "\n\n".join(f"{heads[k]}\n{v}" for k, v in blocks)
    else:
        if target_model == "gemini":
            order = {"role": 0, "context": 1, "input": 2, "task": 3, "constraints": 4, "output_format": 5}
            blocks = sorted(blocks, key=lambda b: order.get(b[0], 99))
        parts: List[str] = []
        for k, v in blocks:
            if k == "role":
                parts.append(v)
            elif k == "task":
                prefix = "Goal" if target_model == "reasoning" else ("Subject & scene" if target_model == "image" else "Task")
                parts.append(f"{prefix}: {v}")
            elif k == "input":
                parts.append(f"Input:\n{v}")
            elif k == "context":
                parts.append(v)
            elif k == "constraints":
                lbl = "Constraints" if target_model in {"reasoning", "gemini"} else ("Visual details" if target_model == "image" else "Requirements")
                parts.append(f"{lbl}:\n{v}")
            elif k == "output_format":
                parts.append(f"Output format: {v}")
        improved = "\n\n".join(parts)

    placeholders = list(dict.fromkeys(re.findall(r"\[[A-Z0-9_]+\]", improved)))
    clean_for_scoring = re.sub(r"\[[A-Z0-9_]+\]", "", improved)
    impr_eval = _evaluate_fallback(clean_for_scoring, category, target_model)

    return {
        "improved_prompt": improved,
        "changes": changes,
        "placeholders": placeholders,
        "original_evaluation": orig,
        "improved_evaluation": impr_eval,
        "disclaimer": DISCLAIMER_IMPROVE,
    }


def run_cli(
    action: str,
    prompt: str,
    category: str = "general",
    target_model: str = "general",
) -> Dict[str, Any]:
    trimmed = prompt.strip()
    if not trimmed:
        raise ValueError("Prompt must not be empty.")
    if len(trimmed) > 5000:
        raise ValueError("Prompt must be at most 5000 characters.")
    if category not in VALID_CATEGORIES:
        raise ValueError(f"Invalid category '{category}'. Choose from: {', '.join(VALID_CATEGORIES)}")
    if target_model not in VALID_TARGET_MODELS:
        raise ValueError(f"Invalid target_model '{target_model}'. Choose from: {', '.join(VALID_TARGET_MODELS)}")

    repo_engine = _load_repo_engine()
    engine_source = "repo" if repo_engine else "portable_fallback"

    if action in ("analyze", "evaluate"):
        if repo_engine:
            evaluate_fn, _ = repo_engine
            result = evaluate_fn(trimmed, category=category, target_model=target_model)
        else:
            result = _evaluate_fallback(trimmed, category=category, target_model=target_model)
        return {
            "action": "analyze",
            "engine": engine_source,
            "category": category,
            "target_model": target_model,
            **result,
        }

    if repo_engine:
        evaluate_fn, improve_fn = repo_engine
        orig_eval = evaluate_fn(trimmed, category=category, target_model=target_model)
        result = improve_fn(trimmed, category=category, orig_eval=orig_eval, target_model=target_model)
        result["disclaimer"] = DISCLAIMER_IMPROVE
    else:
        result = _improve_fallback(trimmed, category=category, target_model=target_model)
    return {
        "action": "improve",
        "engine": engine_source,
        "category": category,
        "target_model": target_model,
        **result,
    }


def _print_human(data: Dict[str, Any]) -> None:
    if data["action"] == "analyze":
        print(f"Overall Score: {data['overall_score']}/100 ({data['label']})")
        print(f"Category: {data['category']} | Target AI: {data['target_model']} | Engine: {data['engine']}")
        print("\nDimensions:")
        for name, info in data["scores"].items():
            print(f"  - {name.replace('_', ' ').title()}: {info['score']}/100 ({int(info['weight']*100)}%)")
        if data.get("conflicts"):
            print("\nConflicts:")
            for c in data["conflicts"]:
                print(f"  * {c['description']}")
        if data.get("notices"):
            print("\nNotices:")
            for n in data["notices"]:
                print(f"  * {n}")
        if data.get("suggestions"):
            print("\nSuggestions:")
            for s in data["suggestions"]:
                print(f"  - {s}")
        print(f"\nDisclaimer: {data['disclaimer']}")
    else:
        orig_s = data["original_evaluation"]["overall_score"]
        impr_s = data["improved_evaluation"]["overall_score"]
        print(f"Score Change: {orig_s}/100 -> {impr_s}/100 (Category: {data['category']} | Target AI: {data['target_model']} | Engine: {data['engine']})")
        print("\n--- Improved Prompt ---")
        print(data["improved_prompt"])
        if data.get("placeholders"):
            print("\nPlaceholders to fill:")
            for p in data["placeholders"]:
                print(f"  - {p}")
        print(f"\nDisclaimer: {data['disclaimer']}")


def main() -> int:
    parser = argparse.ArgumentParser(description="PromptIQ cross-platform evaluation & improvement CLI")
    parser.add_argument("action", choices=["analyze", "evaluate", "improve"], help="Operation to run")
    parser.add_argument("prompt", nargs="?", help="Prompt text (or pass via --file or stdin)")
    parser.add_argument("--file", "-f", help="Read prompt text from file")
    parser.add_argument("--category", "-c", default="general", choices=VALID_CATEGORIES, help="Prompt category")
    parser.add_argument("--target-model", "-t", default="general", choices=VALID_TARGET_MODELS, help="Target AI model")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    prompt_text = args.prompt
    if args.file:
        prompt_text = Path(args.file).read_text(encoding="utf-8")
    elif prompt_text is None and not sys.stdin.isatty():
        prompt_text = sys.stdin.read()

    if prompt_text is None:
        print("Error: Provide prompt text as an argument, via --file, or via stdin.", file=sys.stderr)
        return 2

    try:
        output = run_cli(args.action, prompt_text, category=args.category, target_model=args.target_model)
    except ValueError as exc:
        if args.json:
            print(json.dumps({"error": str(exc)}, indent=2))
        else:
            print(f"Validation error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(output, indent=2))
    else:
        _print_human(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
