import re
from typing import Tuple
from app.evaluation.utils import get_content_words

REFUSAL_PATTERNS = [
    r"\bi cannot\b",
    r"\bi am unable to\b",
    r"\bas an ai\b",
    r"\bas a language model\b",
    r"\bi can't fulfill\b",
    r"\bi apologize\b",
]


def validate_ai_output(original_prompt: str, ai_output: str) -> Tuple[bool, str]:
    """
    Validates Ollama generated prompt per Appendix D.2:
    - non-empty
    - <= 6000 chars
    - contains >= 60% of original prompt's content words (intent preservation)
    - contains no refusal boilerplate
    Returns (is_valid, failure_reason)
    """
    trimmed = ai_output.strip()
    if not trimmed:
        return False, "output_empty"

    if len(trimmed) > 6000:
        return False, "output_too_long"

    lower_output = trimmed.lower()
    for pattern in REFUSAL_PATTERNS:
        if re.search(pattern, lower_output):
            return False, "output_refusal"

    orig_content = get_content_words(original_prompt)
    if orig_content:
        ai_words = set(re.findall(r"\b[a-zA-Z]{2,}\b", lower_output))
        preserved = [w for w in orig_content if w in ai_words]
        ratio = len(preserved) / len(orig_content)
        if ratio < 0.60:
            return False, "output_failed_validation"

    return True, ""
