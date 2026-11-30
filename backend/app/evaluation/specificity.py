import re
from typing import List
from app.evaluation.rubric import (
    AUDIENCE_KEYWORDS,
    SCOPE_DEPTH_KEYWORDS,
    EXAMPLE_KEYWORDS,
    CATEGORY_SPECIFICS,
)
from app.evaluation.utils import (
    Signal,
    ParameterResult,
    get_words,
    strip_code_fences,
)


def score_specificity(prompt: str, category: str = "general") -> ParameterResult:
    """
    Scores Specificity (0-100) per Appendix A.2 & Appendix B:
    - Word count: <10: 0; 10-24: 10; 25-59: 20; >= 60: 30 (max 30)
    - Concrete specifics (digits, quoted strings, capitalized entities, technical terms): 0: 0; 1-2: 10; >= 3: 20 (max 20)
    - Audience stated (15 pts)
    - Scope/depth stated (15 pts)
    - Example or reference given (10 pts)
    - Category-specific signal (10 pts)
    """
    trimmed = prompt.strip()
    words = get_words(trimmed)
    word_count = len(words)
    text_lower = trimmed.lower()
    matched: List[Signal] = []
    missed: List[Signal] = []

    # 1. Word count
    if word_count >= 60:
        matched.append(Signal(id="word_count_detail", label=f"Extensive detail ({word_count} words >= 60)", points=30, max_points=30))
    elif word_count >= 25:
        matched.append(Signal(id="word_count_detail", label=f"Moderate detail ({word_count} words, 25-59)", points=20, max_points=30))
        missed.append(Signal(id="word_count_expand", label="Expand detail to >= 60 words for maximum depth", points=0, max_points=10))
    elif word_count >= 10:
        matched.append(Signal(id="word_count_detail", label=f"Basic detail ({word_count} words, 10-24)", points=10, max_points=30))
        missed.append(Signal(id="word_count_expand", label="Expand prompt to 25+ words for higher specificity", points=0, max_points=20))
    else:
        missed.append(Signal(id="word_count_detail", label="Prompt is very brief (< 10 words)", points=0, max_points=30))

    # 2. Concrete specifics (digits, quotes, capitalized names/entities, technical terms)
    # Digits
    digits = re.findall(r"\b\d+(?:-\w+)?\b", trimmed)
    # Quoted strings
    quoted = re.findall(r'"[^"\n]+"|\'[^\'\n]+\'', trimmed)
    # Mid-sentence capitalized words (like ISBN, FastAPI, SQLite)
    mid_cap = re.findall(r"(?<=[a-z0-9,;]\s)([A-Z][a-zA-Z0-9_-]+)", trimmed)
    total_specifics = len(digits) + len(quoted) + len(mid_cap)

    if total_specifics >= 3:
        matched.append(Signal(id="concrete_specifics", label=f"Strong concrete specifics ({total_specifics} entities/digits/terms)", points=20, max_points=20))
    elif total_specifics >= 1:
        matched.append(Signal(id="concrete_specifics", label=f"Basic concrete specifics ({total_specifics} found)", points=10, max_points=20))
        missed.append(Signal(id="concrete_specifics_more", label="Include at least 3 concrete numbers, terms, or entity names", points=0, max_points=10))
    else:
        missed.append(Signal(id="concrete_specifics", label="No concrete specifics (names, digits, or technical terms)", points=0, max_points=20))

    # 3. Audience stated
    has_audience = False
    for aud in AUDIENCE_KEYWORDS:
        if aud in text_lower or re.search(r"\b" + re.escape(aud) + r"\b", text_lower):
            has_audience = True
            break
    # Check for "to a X-year-old" or "for developers"
    if not has_audience and re.search(r"\b(?:to|for)\s+(?:a\s+)?(?:\d+-year-old|developers|engineers|students|beginners|readers|kids|children)\b", text_lower):
        has_audience = True

    if has_audience:
        matched.append(Signal(id="audience_stated", label="Target audience clearly stated", points=15, max_points=15))
    else:
        missed.append(Signal(id="audience_stated", label="No target audience specified", points=0, max_points=15))

    # 4. Scope / depth stated
    has_scope = False
    for sc in SCOPE_DEPTH_KEYWORDS:
        if re.search(r"\b" + re.escape(sc) + r"\b", text_lower):
            has_scope = True
            break
    if not has_scope and re.search(r"\b\d+\s+(?:words|examples|points|steps|lines|paragraphs|slides)\b", text_lower):
        has_scope = True

    if has_scope:
        matched.append(Signal(id="scope_stated", label="Scope or depth explicitly indicated", points=15, max_points=15))
    else:
        missed.append(Signal(id="scope_stated", label="No scope or depth indicator specified", points=0, max_points=15))

    # 5. Example or reference given
    has_example = False
    for ex in EXAMPLE_KEYWORDS:
        if re.search(r"\b" + re.escape(ex) + r"\b", text_lower):
            has_example = True
            break

    if has_example:
        matched.append(Signal(id="example_given", label="Reference, example, or analogy provided", points=10, max_points=10))
    else:
        missed.append(Signal(id="example_given", label="Provide an example or reference", points=0, max_points=10))

    # 6. Category-specific signal (+10)
    has_cat_signal = False
    cat_label = ""
    if category == "coding":
        coding_terms = CATEGORY_SPECIFICS.get("coding", [])
        for term in coding_terms:
            if re.search(r"\b" + re.escape(term) + r"\b", text_lower):
                has_cat_signal = True
                cat_label = f"Programming language/framework identified: '{term}'"
                break
    elif category == "content_writing":
        content_terms = CATEGORY_SPECIFICS.get("content_writing", [])
        for term in content_terms:
            if re.search(r"\b" + re.escape(term) + r"\b", text_lower):
                has_cat_signal = True
                cat_label = f"Content type identified: '{term}'"
                break
    elif category == "education":
        edu_terms = CATEGORY_SPECIFICS.get("education", [])
        for term in edu_terms:
            if re.search(r"\b" + re.escape(term) + r"\b", text_lower):
                has_cat_signal = True
                cat_label = f"Learner level or objective identified: '{term}'"
                break
    elif category == "research":
        res_terms = CATEGORY_SPECIFICS.get("research", [])
        for term in res_terms:
            if re.search(r"\b" + re.escape(term) + r"\b", text_lower):
                has_cat_signal = True
                cat_label = f"Research scope, period, or citation requirement: '{term}'"
                break
    elif category == "image_generation":
        img_terms = CATEGORY_SPECIFICS.get("image_generation", [])
        found_img_terms = [t for t in img_terms if re.search(r"\b" + re.escape(t) + r"\b", text_lower)]
        if len(found_img_terms) >= 2 or re.search(r"\b\d+:\d+\b", text_lower):
            has_cat_signal = True
            cat_label = f"Visual descriptors provided: {', '.join(found_img_terms[:3])}"
    else:  # general
        if total_specifics >= 1:
            has_cat_signal = True
            cat_label = "Concrete number or named entity provided"

    if has_cat_signal:
        matched.append(Signal(id="category_specific", label=cat_label or "Category-specific signal matched", points=10, max_points=10))
    else:
        missed.append(Signal(id="category_specific", label=f"Missing category-specific detail for '{category}'", points=0, max_points=10))

    final_score = min(100, sum(s.points for s in matched))
    return ParameterResult(score=final_score, matched=matched, missed=missed)
