import re
from typing import List, Dict, Any


def detect_conflicts(prompt: str) -> List[Dict[str, Any]]:
    """
    Detects conflicting instructions in prompt according to Appendix A.6.
    Returns list of dicts: {"type": str, "description": str, "evidence": list[str]}
    """
    conflicts = []
    text_lower = prompt.lower()

    # 1. Length conflict: (short|brief|concise) vs (detailed|comprehensive|in-depth|exhaustive)
    short_matches = re.findall(r"\b(short|brief|concise)\b", text_lower)
    detailed_matches = re.findall(r"\b(detailed|comprehensive|in-depth|exhaustive)\b", text_lower)
    if short_matches and detailed_matches:
        conflicts.append({
            "type": "length_conflict",
            "description": "Contradictory length constraints: requested both concise and detailed content.",
            "evidence": [short_matches[0], detailed_matches[0]]
        })

    # 2. Numeric conflict: max smaller than min for the same unit
    # e.g., "under 50 words but at least 500 words"
    max_patterns = re.findall(r"\b(?:under|less than|at most|no more than)\s+(\d+)\s+([a-zA-Z]+)\b", text_lower)
    min_patterns = re.findall(r"\b(?:at least|minimum|more than)\s+(\d+)\s+([a-zA-Z]+)\b", text_lower)
    for max_val, max_unit in max_patterns:
        # Normalize unit (words vs word, lines vs line)
        norm_max_unit = max_unit.rstrip("s")
        for min_val, min_unit in min_patterns:
            norm_min_unit = min_unit.rstrip("s")
            if norm_max_unit == norm_min_unit and int(max_val) < int(min_val):
                conflicts.append({
                    "type": "numeric_conflict",
                    "description": f"Numeric impossibility: maximum of {max_val} {max_unit} is less than minimum of {min_val} {min_unit}.",
                    "evidence": [f"under {max_val} {max_unit}", f"at least {min_val} {min_unit}"]
                })

    # 3. Tone conflict: formal vs (casual|informal|slangy)
    formal_matches = re.findall(r"\b(formal)\b", text_lower)
    casual_matches = re.findall(r"\b(casual|informal|slangy)\b", text_lower)
    if formal_matches and casual_matches:
        conflicts.append({
            "type": "tone_conflict",
            "description": "Contradictory tone instructions: requested both formal and casual styles.",
            "evidence": [formal_matches[0], casual_matches[0]]
        })

    # 4. Audience level conflict: (beginner|simple|eli5) vs (advanced|expert-level|graduate-level)
    beg_matches = re.findall(r"\b(beginner|simple|eli5)\b", text_lower)
    adv_matches = re.findall(r"\b(advanced|expert-level|graduate-level)\b", text_lower)
    if beg_matches and adv_matches:
        conflicts.append({
            "type": "audience_conflict",
            "description": "Contradictory target audience levels: requested both beginner and advanced levels.",
            "evidence": [beg_matches[0], adv_matches[0]]
        })

    # 5. Format conflict: (bullet points|list) vs ("paragraph only"|"no bullet points"|"no lists"), or (json) vs ("plain text only")
    list_matches = re.findall(r"\b(bullet points|bulleted|list|lists)\b", text_lower)
    no_list_matches = re.findall(r"\b(paragraph only|no bullet points|no lists|paragraphs only)\b", text_lower)
    if list_matches and no_list_matches:
        conflicts.append({
            "type": "format_conflict",
            "description": "Contradictory formatting requirements: requested lists while also specifying no lists.",
            "evidence": [list_matches[0], no_list_matches[0]]
        })

    json_matches = re.findall(r"\bjson\b", text_lower)
    plain_text_matches = re.findall(r"\bplain text only\b", text_lower)
    if json_matches and plain_text_matches:
        conflicts.append({
            "type": "format_conflict",
            "description": "Contradictory formatting requirements: requested JSON while also specifying plain text only.",
            "evidence": ["json", "plain text only"]
        })

    # 6. Inclusion / exclusion conflict: "include X" vs "do not include X"
    inc_items = re.findall(r"\binclude\s+([a-zA-Z]+)\b", text_lower)
    exc_items = re.findall(r"\b(?:do not include|don't include|avoid|never include|without)\s+([a-zA-Z]+)\b", text_lower)
    for item in inc_items:
        norm_item = item.rstrip("s")
        for exc in exc_items:
            norm_exc = exc.rstrip("s")
            if norm_item == norm_exc and norm_item not in ["a", "the", "any"]:
                conflicts.append({
                    "type": "inclusion_exclusion_conflict",
                    "description": f"Contradictory inclusion/exclusion constraints regarding '{norm_item}'.",
                    "evidence": [f"include {item}", f"do not include {exc}"]
                })

    return conflicts
