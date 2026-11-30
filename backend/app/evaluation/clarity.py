import re
from typing import List, Optional
from app.evaluation.rubric import IMPERATIVE_VERBS
from app.evaluation.utils import (
    Signal,
    ParameterResult,
    get_words,
    get_content_words,
    find_vague_words,
    has_code_fence,
    has_quoted_text,
    strip_quotes_and_code,
)
from app.evaluation.conflicts import detect_conflicts


def is_image_subject(prompt: str) -> bool:
    """Checks if image generation prompt has a clear subject noun phrase."""
    trimmed = prompt.strip().lower()
    if re.match(r"^(a|an|the)\s+[\w\s]+", trimmed):
        return True
    subjects = [
        "cabin", "portrait", "landscape", "person", "dog", "cat", "city",
        "forest", "mountain", "car", "room", "building", "robot", "character",
        "woman", "man", "tree", "scene", "photo", "shot", "illustration"
    ]
    for sub in subjects:
        if re.search(r"\b" + sub + r"\b", trimmed):
            return True
    return False


def score_clarity(prompt: str, category: str = "general", conflicts: Optional[List] = None) -> ParameterResult:
    """
    Scores Clarity (0-100) per Appendix A.1.
    """
    trimmed = prompt.strip()
    words = get_words(trimmed)
    word_count = len(words)
    content_words = get_content_words(trimmed)
    matched: List[Signal] = []
    missed: List[Signal] = []

    # 1. Action verb / Subject
    clean_text = strip_quotes_and_code(trimmed).lower()
    found_imperatives = []
    for verb in IMPERATIVE_VERBS:
        if re.search(r"\b" + re.escape(verb) + r"\b", clean_text):
            found_imperatives.append(verb)

    has_action_verb = False
    action_label = ""
    if category == "image_generation":
        if found_imperatives or is_image_subject(trimmed):
            has_action_verb = True
            action_label = "Clear visual subject noun phrase" if not found_imperatives else f"Action verb: '{found_imperatives[0]}'"
    else:
        if found_imperatives:
            has_action_verb = True
            action_label = f"Clear action verb: '{found_imperatives[0]}'"

    if has_action_verb:
        matched.append(Signal(id="action_verb", label=action_label, points=25, max_points=25))
    else:
        missed.append(Signal(
            id="action_verb",
            label="Clear action verb present (e.g. write, create, explain)" if category != "image_generation" else "Clear subject noun phrase",
            points=0,
            max_points=25
        ))

    # 2. Focused task (distinct imperatives)
    distinct_imperatives_count = len(set(found_imperatives))
    if distinct_imperatives_count <= 3:
        matched.append(Signal(id="focused_task", label="Focused task (<= 3 distinct directives)", points=15, max_points=15))
    elif distinct_imperatives_count <= 5:
        matched.append(Signal(id="focused_task", label="Moderately focused task (4-5 directives)", points=8, max_points=15))
        missed.append(Signal(id="focused_task_overflow", label="Reduce multiple competing commands to <= 3", points=0, max_points=7))
    else:
        missed.append(Signal(id="focused_task", label="Too many competing action verbs (> 5)", points=0, max_points=15))

    # 3. Word count / Length
    if word_count >= 10:
        matched.append(Signal(id="clarity_length", label="Sufficient prompt length (>= 10 words)", points=20, max_points=20))
    elif word_count >= 5:
        matched.append(Signal(id="clarity_length", label="Moderate prompt length (>= 5 words)", points=10, max_points=20))
        missed.append(Signal(id="clarity_length_short", label="Expand prompt to at least 10 words", points=0, max_points=10))
    else:
        missed.append(Signal(id="clarity_length", label="Prompt is very short (< 5 words)", points=0, max_points=20))

    # 4. Complete request
    ends_with_punc = bool(re.search(r"[.!?]\s*$", trimmed))
    if word_count >= 6 or ends_with_punc:
        matched.append(Signal(id="complete_request", label="Reads as a complete request", points=10, max_points=10))
    else:
        missed.append(Signal(id="complete_request", label="Complete sentence or punctuation missing", points=0, max_points=10))

    # 5. Vague words (awarded ONLY if word_count >= 5 AND content_words >= 3 for non-degenerate text)
    vague_found = find_vague_words(trimmed)
    if word_count >= 5 and len(content_words) >= 3:
        if len(vague_found) == 0:
            matched.append(Signal(id="no_vague_words", label="No vague words found", points=15, max_points=15))
        elif len(vague_found) == 1:
            matched.append(Signal(id="no_vague_words", label=f"Only 1 vague word found ('{vague_found[0]}')", points=8, max_points=15))
            missed.append(Signal(id="vague_word_detail", label=f"Replace vague word '{vague_found[0]}' with specific terms", points=0, max_points=7))
        else:
            missed.append(Signal(id="no_vague_words", label=f"Multiple vague words found: {', '.join(vague_found[:3])}", points=0, max_points=15))
    else:
        missed.append(Signal(id="no_vague_words", label="Avoid vague words and provide more content", points=0, max_points=15))

    # 6. Content words (>= 3)
    if len(content_words) >= 3:
        matched.append(Signal(id="content_words", label=f"Contains {len(content_words)} content words (>= 3)", points=15, max_points=15))
    else:
        missed.append(Signal(id="content_words", label="Contains fewer than 3 content words", points=0, max_points=15))

    # Penalties
    starts_with_pronoun = bool(re.match(r"^(it|this|that|these|those)\b", trimmed, re.IGNORECASE))
    verb_pronoun = bool(re.match(r"^(make|fix|improve|change|do|rewrite)\s+(it|this|that|these|those)\b", trimmed, re.IGNORECASE))
    has_antecedent = has_quoted_text(trimmed) or has_code_fence(trimmed)

    penalty_points = 0
    if (starts_with_pronoun or verb_pronoun) and not has_antecedent:
        penalty_points += 15
        missed.append(Signal(
            id="dangling_reference",
            label="Dangling reference: specify what 'it' or 'this' refers to",
            points=-15,
            max_points=0
        ))

    # Conflict penalty
    if conflicts is None:
        conflicts = detect_conflicts(trimmed)
    conflict_count = len(conflicts)
    if conflict_count > 0:
        c_penalty = min(conflict_count * 20, 40)
        penalty_points += c_penalty
        missed.append(Signal(
            id="conflict_penalty",
            label=f"Conflicting instructions detected ({conflict_count} conflict(s))",
            points=-c_penalty,
            max_points=0
        ))

    earned = sum(s.points for s in matched)
    final_score = max(0, min(100, earned - penalty_points))

    return ParameterResult(score=final_score, matched=matched, missed=missed)
