import re
import difflib
from typing import List, Dict


def tokenize_with_whitespace(text: str) -> List[str]:
    """Tokenizes string into words while keeping whitespace tokens intact."""
    return re.findall(r"\S+|\s+", text)


def compute_diff(original: str, improved: str) -> List[Dict[str, str]]:
    """
    Produces word-level diff segments per Appendix D.3 using SequenceMatcher.
    Returns list of dicts: {"type": "equal" | "added" | "removed", "text": str}
    Consecutive segments of the same type are merged.
    """
    orig_tokens = tokenize_with_whitespace(original)
    impr_tokens = tokenize_with_whitespace(improved)

    matcher = difflib.SequenceMatcher(None, orig_tokens, impr_tokens, autojunk=False)
    raw_segments: List[Dict[str, str]] = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            raw_segments.append({
                "type": "equal",
                "text": "".join(orig_tokens[i1:i2])
            })
        elif tag == "delete":
            raw_segments.append({
                "type": "removed",
                "text": "".join(orig_tokens[i1:i2])
            })
        elif tag == "insert":
            raw_segments.append({
                "type": "added",
                "text": "".join(impr_tokens[j1:j2])
            })
        elif tag == "replace":
            raw_segments.append({
                "type": "removed",
                "text": "".join(orig_tokens[i1:i2])
            })
            raw_segments.append({
                "type": "added",
                "text": "".join(impr_tokens[j1:j2])
            })

    # Merge adjacent segments of the same type
    merged: List[Dict[str, str]] = []
    for seg in raw_segments:
        if not seg["text"]:
            continue
        if merged and merged[-1]["type"] == seg["type"]:
            merged[-1]["text"] += seg["text"]
        else:
            merged.append(seg)

    return merged
