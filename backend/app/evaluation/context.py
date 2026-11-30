import re
from typing import List
from app.evaluation.rubric import (
    ROLE_KEYWORDS,
    BACKGROUND_KEYWORDS,
    IMAGE_BACKGROUND_KEYWORDS,
    GOAL_KEYWORDS,
    USE_CASE_KEYWORDS,
)
from app.evaluation.utils import (
    Signal,
    ParameterResult,
    has_code_fence,
    has_quoted_text,
)

FORMAT_NOUNS = {
    "story", "short story", "poem", "paragraph", "paragraphs", "list", "bullet",
    "table", "json", "csv", "summary", "dialogue", "script", "code", "guide",
    "essay", "overview", "report"
}


def score_context(prompt: str, category: str = "general") -> ParameterResult:
    """
    Scores Context (0-100) per Appendix A.3:
    - Role/persona (20 pts)
    - Background/situation (25 pts) (Image generation: setting/time/mood descriptors count)
    - Goal/purpose (20 pts)
    - Use-case/platform/destination (15 pts)
    - Input material provided (20 pts)
    """
    trimmed = prompt.strip()
    text_lower = trimmed.lower()
    matched: List[Signal] = []
    missed: List[Signal] = []

    # 1. Role / Persona (20 pts)
    has_role = False
    if category != "image_generation":
        if re.search(r"\b(?:act as|you are a|you are an|role:|pretend to be|persona:)\b", text_lower):
            has_role = True
        elif re.search(r"\bas (?:a|an)\s+([a-zA-Z\s]+?)(?:[.,;]|$)", text_lower):
            match = re.search(r"\bas (?:a|an)\s+([a-zA-Z\s]+?)(?:[.,;]|$)", text_lower)
            candidate = match.group(1).strip()
            is_format = any(fn in candidate for fn in FORMAT_NOUNS)
            if not is_format:
                has_role = True

    if has_role:
        matched.append(Signal(id="role_persona", label="Role/persona defined (e.g. 'Act as...')", points=20, max_points=20))
    else:
        if category != "image_generation":
            missed.append(Signal(id="role_persona", label="Assign a role or persona (e.g., 'Act as an expert...')", points=0, max_points=20))

    # 2. Background / Situation (25 pts)
    has_bg = False
    if category == "image_generation":
        for ibg in IMAGE_BACKGROUND_KEYWORDS:
            if re.search(r"\b" + re.escape(ibg) + r"\b", text_lower):
                has_bg = True
                break
        if not has_bg and re.search(r"\b(snowy|sunny|rainy|dusk|dawn|night|warm light|fog|forest|cabin|room)\b", text_lower):
            has_bg = True
    else:
        for bg in BACKGROUND_KEYWORDS:
            if re.search(r"\b" + re.escape(bg) + r"\b", text_lower):
                has_bg = True
                break

    if has_bg:
        matched.append(Signal(id="background_situation", label="Background context or scenario provided", points=25, max_points=25))
    else:
        missed.append(Signal(id="background_situation", label="Provide background context or project situation", points=0, max_points=25))

    # 3. Goal / Purpose (20 pts)
    has_goal = False
    for g in GOAL_KEYWORDS:
        if re.search(r"\b" + re.escape(g) + r"\b", text_lower):
            has_goal = True
            break

    if has_goal:
        matched.append(Signal(id="goal_purpose", label="Clear objective or goal stated (e.g. 'so that...')", points=20, max_points=20))
    else:
        missed.append(Signal(id="goal_purpose", label="Clarify the goal or why this output is needed", points=0, max_points=20))

    # 4. Use-case / Platform / Destination (15 pts)
    has_use_case = False
    for uc in USE_CASE_KEYWORDS:
        if re.search(r"\b" + re.escape(uc) + r"\b", text_lower):
            has_use_case = True
            break

    if has_use_case:
        matched.append(Signal(id="use_case_platform", label="Use-case, platform, or destination defined", points=15, max_points=15))
    else:
        missed.append(Signal(id="use_case_platform", label="Mention the target platform or end use-case", points=0, max_points=15))

    # 5. Input material provided (20 pts)
    has_input = has_quoted_text(trimmed) or has_code_fence(trimmed)
    if not has_input and re.search(r"(?:the following (?:text|code|data|article):|input material:|source:)", text_lower):
        has_input = True

    if has_input:
        matched.append(Signal(id="input_material", label="Reference input material or data provided", points=20, max_points=20))
    else:
        missed.append(Signal(id="input_material", label="Provide source text, code snippet, or data to work with", points=0, max_points=20))

    final_score = min(100, sum(s.points for s in matched))
    return ParameterResult(score=final_score, matched=matched, missed=missed)
