import re
from typing import List
from app.evaluation.rubric import (
    LENGTH_KEYWORDS,
    TONE_KEYWORDS,
    INCLUSION_KEYWORDS,
    EXCLUSION_KEYWORDS,
    TECHNICAL_KEYWORDS,
)
from app.evaluation.utils import Signal, ParameterResult


def score_constraints(prompt: str, category: str = "general") -> ParameterResult:
    """
    Scores Constraints (0-100) per Appendix A.4:
    - Length/size limit (25 pts)
    - Tone/style (20 pts)
    - Inclusion requirement (20 pts)
    - Exclusion/negative constraint (20 pts)
    - Technical/scope constraint (15 pts)
    """
    trimmed = prompt.strip()
    text_lower = trimmed.lower()
    matched: List[Signal] = []
    missed: List[Signal] = []

    # 1. Length/size limit (25 pts)
    has_length = False
    if re.search(r"\b(?:under|less than|at least|at most|no more than|within|\b\d+\s*(?:to|-)\s*\d+)\s*\d*\s*(?:words|lines|sentences|paragraphs|slides|pages|characters)\b", text_lower):
        has_length = True
    elif re.search(r"\b(?:in under|under|around)\s+\d+\s+(?:words|lines|sentences|paragraphs|slides)\b", text_lower):
        has_length = True
    elif re.search(r"\b(?:short|concise|brief|detailed summary)\b", text_lower):
        has_length = True

    if has_length:
        matched.append(Signal(id="length_constraint", label="Explicit length or size limit defined", points=25, max_points=25))
    else:
        missed.append(Signal(id="length_constraint", label="Specify length or word count limits (e.g. 'under 200 words')", points=0, max_points=25))

    # 2. Tone / style (20 pts)
    has_tone = False
    for tone in TONE_KEYWORDS:
        if re.search(r"\b" + re.escape(tone) + r"\b", text_lower):
            has_tone = True
            break

    if has_tone:
        matched.append(Signal(id="tone_constraint", label="Tone or stylistic constraint specified", points=20, max_points=20))
    else:
        missed.append(Signal(id="tone_constraint", label="Define desired tone (e.g. professional, casual, technical)", points=0, max_points=20))

    # 3. Inclusion requirement (20 pts)
    has_inclusion = False
    for inc in INCLUSION_KEYWORDS:
        if re.search(r"\b" + re.escape(inc) + r"\b", text_lower):
            has_inclusion = True
            break
    if not has_inclusion and re.search(r"\bwith (?:type hints|docstrings|examples|citations|references)\b", text_lower):
        has_inclusion = True

    if has_inclusion:
        matched.append(Signal(id="inclusion_constraint", label="Explicit inclusion requirement present", points=20, max_points=20))
    else:
        missed.append(Signal(id="inclusion_constraint", label="Specify required elements (e.g. 'must include examples')", points=0, max_points=20))

    # 4. Exclusion / negative constraint (20 pts)
    has_exclusion = False
    for exc in EXCLUSION_KEYWORDS:
        if re.search(r"\b" + re.escape(exc) + r"\b", text_lower):
            has_exclusion = True
            break
    if not has_exclusion and re.search(r"\bno\s+(?:text|people|watermark|blur|background|intro|fluff)\b", text_lower):
        has_exclusion = True

    if has_exclusion:
        matched.append(Signal(id="exclusion_constraint", label="Exclusion or negative constraint specified", points=20, max_points=20))
    else:
        missed.append(Signal(id="exclusion_constraint", label="Specify negative constraints (e.g. 'do not use external libraries')", points=0, max_points=20))

    # 5. Technical / scope constraint (15 pts)
    has_tech = False
    if category == "image_generation":
        # Camera shot/angle, aspect ratio, volumetric/lighting tech, render engine
        if re.search(r"\b(?:wide-angle|close-up|macro|aerial|isometric|volumetric|octane|unreal engine|16:9|4:3|1:1|9:16|4k|8k)\b", text_lower):
            has_tech = True
    else:
        for tech in TECHNICAL_KEYWORDS:
            if re.search(r"\b" + re.escape(tech) + r"\b", text_lower):
                has_tech = True
                break
        if not has_tech and re.search(r"\b(?:using|in)\s+(?:python|fastapi|sqlite|pytest|react|typescript|sql|docker)\b", text_lower):
            has_tech = True

    if has_tech:
        matched.append(Signal(id="technical_constraint", label="Technical, platform, or tooling constraint stated", points=15, max_points=15))
    else:
        missed.append(Signal(id="technical_constraint", label="Define technical environment, version, or library constraints", points=0, max_points=15))

    final_score = min(100, sum(s.points for s in matched))
    return ParameterResult(score=final_score, matched=matched, missed=missed)
