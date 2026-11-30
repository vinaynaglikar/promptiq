from typing import Dict, List, Tuple
from app.evaluation.rubric import WEIGHTS
from app.evaluation.utils import ParameterResult, Signal

# Mappings from missed signal IDs to actionable suggestions
ACTIONABLE_SUGGESTIONS: Dict[str, str] = {
    "action_verb": "Start with a clear, direct imperative verb (e.g., 'Write', 'Create', 'Explain', 'Analyze').",
    "focused_task": "Focus the prompt on 1–3 specific directives rather than multiple competing tasks.",
    "focused_task_overflow": "Streamline instructions to at most 3 core goals.",
    "clarity_length": "Expand your prompt to at least 10 words to provide clearer instructions.",
    "clarity_length_short": "Provide more descriptive instructions (target at least 10 words).",
    "complete_request": "Ensure your prompt forms a complete sentence ending with appropriate punctuation.",
    "no_vague_words": "Replace vague words like 'things', 'stuff', 'better', or 'good' with concrete details.",
    "vague_word_detail": "Replace vague terms with precise criteria and descriptions.",
    "content_words": "Add meaningful content words to specify exactly what you need.",
    "dangling_reference": "Clarify what 'it' or 'this' refers to, or paste the reference material directly.",
    "conflict_penalty": "Resolve conflicting instructions (e.g., short vs. detailed, formal vs. casual).",

    # Specificity
    "word_count_detail": "Add specific context and requirements to expand the prompt's depth.",
    "word_count_expand": "Expand the prompt with more background and criteria.",
    "concrete_specifics": "Include specific digits, named entities, or exact technical terms.",
    "concrete_specifics_more": "Add at least 3 concrete numbers, version names, or domain terms.",
    "audience_stated": "State the target audience (e.g., 'for beginners', 'for developers', 'for busy managers').",
    "scope_stated": "State the scope or depth (e.g., 'detailed', 'in-depth', 'step-by-step', 'under 200 words').",
    "example_given": "Provide a concrete example or reference pattern (e.g. 'such as...', 'like this:').",
    "category_specific": "Add category-specific parameters relevant to your task domain.",

    # Context
    "role_persona": "Assign a persona or expert role (e.g., 'Act as an experienced software engineer').",
    "background_situation": "Provide background context explaining the situation or project setting.",
    "goal_purpose": "Explain the goal or intended outcome (e.g., 'so that...', 'in order to...').",
    "use_case_platform": "Specify the destination platform or medium (e.g., 'for a blog', 'for a REST API').",
    "input_material": "Provide source text, sample data, or code to be processed.",

    # Constraints
    "length_constraint": "Specify a word, line, or paragraph limit (e.g., 'under 150 words', 'in 3 paragraphs').",
    "tone_constraint": "Specify the desired tone or style (e.g., 'professional', 'casual', 'humorous', 'technical').",
    "inclusion_constraint": "State mandatory elements that must be included (e.g., 'must include unit tests and docstrings').",
    "exclusion_constraint": "State negative constraints to avoid unwanted responses (e.g., 'do not use external libraries').",
    "technical_constraint": "Specify technical dependencies, programming languages, or framework versions.",

    # Output format
    "explicit_format": "Explicitly define the output format (e.g., 'bullet points', 'JSON', 'markdown table').",
    "structure_details": "Describe the structural sections (e.g., 'sections: introduction, key findings, conclusion').",
    "output_quantity": "Specify exact quantity of items (e.g., 'at most 3 points', '5 bullet items').",
    "order_template": "Specify the sequencing of results (e.g., 'code block followed by explanation')."
}

CATEGORY_EXTRA_SUGGESTIONS: Dict[str, str] = {
    "general": "Add a concrete example or number.",
    "coding": "Specify language & version; describe input/output; include error message or code; mention edge cases and tests.",
    "content_writing": "State audience, tone, word count, keywords, call to action.",
    "education": "State learner level, objective, duration, include examples and a short quiz/check.",
    "research": "Define research question, time frame, geography, source types, citation style.",
    "image_generation": "Add subject, style, lighting, composition, color palette, aspect ratio, negative prompt."
}


def generate_feedback(
    scores: Dict[str, ParameterResult],
    category: str
) -> Tuple[List[str], List[str], List[str]]:
    """
    Generates:
    - strengths: for each parameter >= 70, up to 2 matched signals in plain English
    - weaknesses: for each parameter < 50, the most valuable missed signal
    - suggestions: missed signals ranked by weight * points_lost, top 5 + domain advice
    """
    strengths: List[str] = []
    weaknesses: List[str] = []
    missed_candidates: List[Tuple[float, str]] = []

    for param_name, result in scores.items():
        weight = WEIGHTS.get(param_name, 0.20)

        # Strengths: >= 70
        if result.score >= 70:
            count = 0
            for sig in result.matched:
                if sig.points > 0 and count < 2:
                    strengths.append(sig.label)
                    count += 1

        # Weaknesses: < 50
        if result.score < 50:
            # find most valuable missed signal
            if result.missed:
                valuable = max(result.missed, key=lambda s: s.max_points)
                weaknesses.append(valuable.label)
            elif result.score == 0:
                weaknesses.append(f"No {param_name.replace('_', ' ')} elements provided")

        # Suggestions pool: weight * points_lost
        for sig in result.missed:
            pts_lost = sig.max_points - max(0, sig.points)
            if pts_lost <= 0 and sig.points < 0:
                pts_lost = abs(sig.points) * 2  # Penalties have high urgency
            impact = weight * pts_lost
            sugg_text = ACTIONABLE_SUGGESTIONS.get(sig.id, sig.label)
            missed_candidates.append((impact, sugg_text))

    # Rank missed candidates by impact
    missed_candidates.sort(key=lambda x: x[0], reverse=True)

    # Deduplicate while preserving order
    seen = set()
    suggestions: List[str] = []
    for _, text in missed_candidates:
        if text not in seen:
            seen.add(text)
            suggestions.append(text)
        if len(suggestions) >= 4:
            break

    # Add category-specific suggestion if available and not redundant
    cat_extra = CATEGORY_EXTRA_SUGGESTIONS.get(category)
    if cat_extra and cat_extra not in seen and len(suggestions) < 5:
        suggestions.append(cat_extra)

    return strengths, weaknesses, suggestions[:5]
