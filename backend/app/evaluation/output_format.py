import re
from typing import List
from app.evaluation.rubric import (
    FORMAT_KEYWORDS,
    STRUCTURE_KEYWORDS,
    ORDER_KEYWORDS,
)
from app.evaluation.utils import Signal, ParameterResult


def score_output_format(prompt: str, category: str = "general") -> ParameterResult:
    """
    Scores Output Format (0-100) per Appendix A.5:
    - Format explicitly named (40 pts)
      (Image Generation: aspect ratio e.g. 16:9, resolution e.g. 4k, medium/photo/illustration)
    - Structure details (25 pts)
    - Quantity of output (15 pts)
    - Order/template (20 pts)
    """
    trimmed = prompt.strip()
    text_lower = trimmed.lower()
    matched: List[Signal] = []
    missed: List[Signal] = []

    # 1. Format explicitly named (40 pts)
    has_format = False
    matched_format_name = ""

    if category == "image_generation":
        # aspect ratio, resolution, medium/photo/illustration/painting
        if re.search(r"\b(?:\d+:\d+|16:9|4:3|1:1|9:16)\b", text_lower):
            has_format = True
            matched_format_name = "aspect ratio"
        elif re.search(r"\b(?:4k|8k|high-res|hd|1080p)\b", text_lower):
            has_format = True
            matched_format_name = "resolution"
        elif re.search(r"\b(?:photo|photography|illustration|painting|digital art|oil painting|3d render)\b", text_lower):
            has_format = True
            matched_format_name = "visual medium"
    else:
        for fmt in FORMAT_KEYWORDS:
            if re.search(r"\b" + re.escape(fmt) + r"\b", text_lower):
                has_format = True
                matched_format_name = fmt
                break

    if has_format:
        matched.append(Signal(id="explicit_format", label=f"Explicit output format named ('{matched_format_name}')", points=40, max_points=40))
    else:
        missed.append(Signal(id="explicit_format", label="Specify output format (e.g. bullet points, JSON, markdown table)", points=0, max_points=40))

    # 2. Structure details (25 pts)
    has_structure = False
    for st in STRUCTURE_KEYWORDS:
        if re.search(r"\b" + re.escape(st) + r"\b", text_lower):
            has_structure = True
            break
    if not has_structure and re.search(r"\b(?:followed by|structure(?:d)? with|include headers|keys:)\b", text_lower):
        has_structure = True

    if has_structure:
        matched.append(Signal(id="structure_details", label="Structural components defined (headings, sections, fields)", points=25, max_points=25))
    else:
        missed.append(Signal(id="structure_details", label="Outline internal structure (sections, headings, or columns)", points=0, max_points=25))

    # 3. Quantity of output (15 pts)
    has_quantity = False
    if re.search(r"\b(?:at most|at least|exactly)?\s*\d+\s*(?:bullet points|points|items|steps|paragraphs|unit tests|rows|sections)\b", text_lower):
        has_quantity = True
    elif re.search(r"\bat most \d+ points\b", text_lower):
        has_quantity = True

    if has_quantity:
        matched.append(Signal(id="output_quantity", label="Specific quantity of output defined", points=15, max_points=15))
    else:
        missed.append(Signal(id="output_quantity", label="Specify exact quantity (e.g. '5 bullet points', '3 paragraphs')", points=0, max_points=15))

    # 4. Order / template (20 pts)
    has_order = False
    for ord_w in ORDER_KEYWORDS:
        if re.search(r"\b" + re.escape(ord_w) + r"\b", text_lower):
            has_order = True
            break

    if has_order:
        matched.append(Signal(id="order_template", label="Sequence or ordering specified (e.g. 'followed by', 'first... then')", points=20, max_points=20))
    else:
        missed.append(Signal(id="order_template", label="Specify ordering or sequence for the output", points=0, max_points=20))

    final_score = min(100, sum(s.points for s in matched))
    return ParameterResult(score=final_score, matched=matched, missed=missed)
