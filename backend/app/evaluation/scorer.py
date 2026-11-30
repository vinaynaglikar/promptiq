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


def evaluate_prompt(prompt: str, category: str = "general") -> Dict[str, Any]:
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

    scores_dict = {
        name: {
            "score": res.score,
            "weight": WEIGHTS[name],
            "matched": [s.to_dict() for s in res.matched],
            "missed": [s.to_dict() for s in res.missed],
        }
        for name, res in param_results.items()
    }

    return {
        "overall_score": overall_score,
        "label": label,
        "scores": scores_dict,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
        "conflicts": conflicts,
        "notices": notices,
        "disclaimer": HEURISTIC_DISCLAIMER,
    }
