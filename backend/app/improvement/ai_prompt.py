"""
System prompt and instructions for optional local AI improvement via Ollama.
"""

from app.improvement.templates import TARGET_MODEL_AI_GUIDANCE

OLLAMA_SYSTEM_PROMPT = (
    "You improve prompts written for AI assistants. "
    "Rewrite the user's prompt so it is clearer, more specific, and well-structured. "
    "Preserve the user's original intent exactly. "
    "Do not add facts, names, numbers, or requirements the user did not imply; "
    "use [UPPERCASE_PLACEHOLDERS] for missing information. "
    "Add a short output-format instruction. "
    "Return only the improved prompt, with no commentary."
)


def build_ollama_system_prompt(target_model: str = "general") -> str:
    """Returns the Ollama system prompt tailored to the selected target AI model."""
    guidance = TARGET_MODEL_AI_GUIDANCE.get(target_model, "")
    if not guidance:
        return OLLAMA_SYSTEM_PROMPT
    return f"{OLLAMA_SYSTEM_PROMPT} {guidance}"
