import re
from dataclasses import dataclass
from typing import List, Tuple
from app.evaluation.rubric import VAGUE_WORDS, STOP_WORDS


@dataclass
class Signal:
    id: str
    label: str
    points: int
    max_points: int

    def to_dict(self):
        return {
            "id": self.id,
            "label": self.label,
            "points": self.points,
            "max_points": self.max_points,
        }


@dataclass
class ParameterResult:
    score: int
    matched: List[Signal]
    missed: List[Signal]


def has_code_fence(text: str) -> bool:
    return bool(re.search(r"```[\s\S]*?```", text))


def has_quoted_text(text: str) -> bool:
    return bool(re.search(r'"[^"\n]{2,}"|\'[^\'\n]{2,}\'', text))


def strip_code_fences(text: str) -> str:
    """Removes fenced code blocks from text."""
    return re.sub(r"```[\s\S]*?```", " ", text)


def strip_quotes_and_code(text: str) -> str:
    """Removes code fences and quoted strings for vague word matching."""
    no_code = strip_code_fences(text)
    no_quotes = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'', " ", no_code)
    return no_quotes


def get_words(text: str) -> List[str]:
    """Returns whitespace-separated words outside code fences."""
    clean = strip_code_fences(text)
    return [w for w in clean.split() if w.strip()]


def get_content_words(text: str) -> List[str]:
    """Returns non-stopword alphanumeric words outside code fences and quotes."""
    clean = strip_quotes_and_code(text).lower()
    raw_words = re.findall(r"\b[a-zA-Z]{2,}\b", clean)
    return [w for w in raw_words if w not in STOP_WORDS]


def find_vague_words(text: str) -> List[str]:
    """Finds occurrences of vague words outside code fences and quotes."""
    clean = strip_quotes_and_code(text).lower()
    found = []
    for vague in VAGUE_WORDS:
        # Match word boundary
        pattern = r"\b" + re.escape(vague) + r"\b"
        matches = re.findall(pattern, clean)
        if matches:
            found.extend(matches)
    return found
