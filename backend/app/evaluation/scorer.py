import re
from typing import Dict, Any, List
from app.evaluation.rubric import WEIGHTS
from app.evaluation.utils import ParameterResult
from app.evaluation.clarity import score_clarity
from app.evaluation.conflicts import detect_conflicts
from app.evaluation.specificity import score_specificity
from app.evaluation.context import score_context
from app.evaluation.constraints import score_constraints
from app.evaluation.output_format import score_output_format
from app.evaluation.suggestions import generate_feedback
from app.evaluation.domain_analyzer import analyze_domain_context
from app.evaluation.utils import find_vague_words

HEURISTIC_DISCLAIMER = (
    "PromptIQ scores are heuristic estimates based on transparent rules about how a prompt is written. "
    "They are not an objective measurement of how well an AI will respond."
)

NON_ENGLISH_INDICATORS = {
    # French
    "le", "la", "les", "de", "des", "un", "une", "du", "et", "pour", "dans", "sur",
    "avec", "en", "au", "aux", "que", "qui", "ce", "cette", "ces", "est", "sont",
    # Spanish
    "el", "los", "las", "del", "por", "con", "para", "como",
    # German
    "der", "die", "das", "und", "den", "von", "zu", "mit", "ist", "im", "nicht", "ein", "eine",
    # Italian
    "il", "lo", "gli", "per", "non"
}


def get_score_label(score: int) -> str:
    """Returns qualitative label for overall score."""
    if score < 30:
        return "Weak"
    elif score < 50:
        return "Needs Work"
    elif score < 70:
        return "Fair"
    elif score < 85:
        return "Good"
    else:
        return "Excellent"


def is_non_english(text: str) -> bool:
    """Detects if prompt appears to be non-English."""
    alpha = [c for c in text if c.isalpha()]
    if not alpha:
        return False

    # Check non-ASCII characters (accents, umlauts, non-Latin alphabets like CJK, Cyrillic, Arabic)
    non_ascii = [c for c in alpha if ord(c) > 127]
    if len(non_ascii) / len(alpha) > 0.04:
        return True

    # Check for foreign stop words
    words = [w.lower() for w in re.findall(r"\b[a-zA-Z]{2,}\b", text)]
    if words:
        foreign_count = sum(1 for w in words if w in NON_ENGLISH_INDICATORS)
        if foreign_count >= 2:
            return True

    return False


def get_target_model_notices(
    trimmed: str,
    category: str,
    target_model: str,
    param_results: Dict[str, ParameterResult],
) -> List[str]:
    """Generates non-scoring advisory notices tailored to the selected target AI model."""
    if not target_model or target_model == "general":
        return []

    notices: List[str] = []
    text_lower = trimmed.lower()
    word_count = len(trimmed.split())

    if target_model == "claude":
        if word_count >= 50 and not re.search(r"<[a-zA-Z_][a-zA-Z0-9_-]*>", trimmed):
            notices.append(
                "Claude responds well when instructions, context, and input data are separated with XML tags (e.g., <context>, <task>)."
            )
    elif target_model == "chatgpt":
        if word_count >= 50 and not re.search(r"(^|\n)\s*(#{1,6}\s|[-*]\s|\d+\.\s)", trimmed):
            notices.append(
                "For ChatGPT, structuring multi-part instructions with Markdown headings or bulleted constraints improves adherence."
            )
    elif target_model == "gemini":
        if word_count >= 50 and param_results["output_format"].score < 50:
            notices.append(
                "For Gemini, place background context before the core task and specify an explicit output schema at the end."
            )
    elif target_model == "reasoning":
        matched_ctx_ids = {s.id for s in param_results["context"].matched}
        has_cot = bool(
            re.search(
                r"\b(step[\s-]by[\s-]step|chain[\s-]of[\s-]thought|think carefully|think through)\b",
                text_lower,
            )
        )
        if "role_persona" in matched_ctx_ids or has_cot:
            notices.append(
                "Reasoning models (o1/o3/R1) perform best with a concise goal, hard constraints, and output schema—avoid heavy persona framing or explicit 'think step-by-step' instructions."
            )
    elif target_model == "image":
        has_conversational = bool(
            re.search(r"\b(act as|please|could you|can you|write me|tell me)\b", text_lower)
        )
        if has_conversational:
            notices.append(
                "Image AI models (Midjourney/Flux) respond best to direct comma-separated visual descriptors, style, lighting, and aspect ratio rather than conversational requests."
            )

    if target_model in {"chatgpt", "claude", "gemini", "reasoning"} and category == "image_generation":
        notices.append(
            "You selected an image generation category with a text model target. Switch Target AI to Image AI for visual prompt formatting."
        )
    elif target_model == "image" and category != "image_generation":
        notices.append(
            "You selected Image AI as the target model. Consider switching Category to Image prompt for visual rubric scoring."
        )

    return notices


def evaluate_prompt(
    prompt: str,
    category: str = "general",
    target_model: str = "general",
) -> Dict[str, Any]:
    """
    Evaluates prompt across 5 parameters and returns complete evaluation dict.
    Deterministic, transparent, reproducible.
    """
    trimmed = prompt.strip()

    # Detect conflicts first for Clarity penalty & warnings
    conflicts = detect_conflicts(trimmed)

    # Score each parameter
    clarity_res = score_clarity(trimmed, category, conflicts)
    specificity_res = score_specificity(trimmed, category)
    context_res = score_context(trimmed, category)
    constraints_res = score_constraints(trimmed, category)
    output_format_res = score_output_format(trimmed, category)

    param_results = {
        "clarity": clarity_res,
        "specificity": specificity_res,
        "context": context_res,
        "constraints": constraints_res,
        "output_format": output_format_res,
    }

    # Calculate overall score using round-half-up (int(x + 0.5))
    raw_sum = (
        clarity_res.score * WEIGHTS["clarity"]
        + specificity_res.score * WEIGHTS["specificity"]
        + context_res.score * WEIGHTS["context"]
        + constraints_res.score * WEIGHTS["constraints"]
        + output_format_res.score * WEIGHTS["output_format"]
    )
    overall_score = max(0, min(100, int(raw_sum + 0.5)))
    label = get_score_label(overall_score)

    strengths, weaknesses, suggestions = generate_feedback(param_results, category)

    notices: List[str] = []
    if is_non_english(trimmed):
        notices.append("The scoring rules are tuned for English prompts; results for other languages may be unreliable.")
    notices.extend(get_target_model_notices(trimmed, category, target_model, param_results))

    scores_dict = {
        name: {
            "score": res.score,
            "weight": WEIGHTS[name],
            "matched": [s.to_dict() for s in res.matched],
            "missed": [s.to_dict() for s in res.missed],
        }
        for name, res in param_results.items()
    }

    domain_analysis = analyze_domain_context(
        trimmed,
        category=category,
        scores=scores_dict,
        conflicts=conflicts,
        vague_words=find_vague_words(trimmed),
    )

    return {
        "detected_intent": domain_analysis["detected_intent"],
        "overall_score": overall_score,
        "label": label,
        "clarity_assessment": domain_analysis["clarity_assessment"],
        "scores": scores_dict,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
        "conflicts": conflicts,
        "notices": notices,
        "missing_information": domain_analysis["missing_information"],
        "clarification": domain_analysis["clarification"],
        "disclaimer": HEURISTIC_DISCLAIMER,
    }
