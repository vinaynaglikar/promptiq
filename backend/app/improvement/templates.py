"""
Default templates and placeholders for PromptIQ Improvement Engine.
Strictly contains default guidance templates, placeholders, and roles.
Never introduces invented facts, specific numbers, or fictional claims.
"""

CATEGORY_ROLES = {
    "coding": "an experienced software engineer",
    "content_writing": "an experienced content writer",
    "education": "an experienced teacher",
    "research": "a careful research assistant",
    "general": "a knowledgeable assistant",
    "image_generation": None,
}

CATEGORY_FORMATS = {
    "general": "Respond in clear, well-organized paragraphs, or use bullet points where helpful.",
    "coding": "Provide the code in a single fenced code block, followed by a brief explanation of how it works.",
    "content_writing": "Structure the piece with a title, an introduction, clearly headed sections, and a conclusion.",
    "education": "Organize as: overview, step-by-step explanation, worked example, and a short practice question.",
    "research": "Organize as: summary, key findings (bulleted), limitations, and a list of sources. Do not fabricate sources; state uncertainty.",
    "image_generation": "Output a single descriptive image prompt on one line, comma-separated, ending with aspect ratio.",
}

# Standard safe negative constraint against hallucination
NO_FABRICATION_CONSTRAINT = "Do not invent facts, statistics, or sources; say so if you are unsure."

TARGET_MODEL_LABELS = {
    "general": "Any AI",
    "chatgpt": "ChatGPT",
    "claude": "Claude",
    "gemini": "Gemini",
    "reasoning": "Reasoning (o1/o3/R1)",
    "image": "Image AI",
}

TARGET_MODEL_AI_GUIDANCE = {
    "general": "",
    "chatgpt": (
        "Target AI is ChatGPT. Structure the rewritten prompt using clear Markdown headings "
        "(such as ### Role, ### Task, ### Constraints, ### Output Format) and bulleted requirements."
    ),
    "claude": (
        "Target AI is Claude. Structure the rewritten prompt using clean XML tags "
        "such as <role>, <task>, <context>, <constraints>, and <output_format>."
    ),
    "gemini": (
        "Target AI is Gemini. Place background context and any reference input before the core task, "
        "and end with explicit constraints and an output schema."
    ),
    "reasoning": (
        "Target AI is a reasoning model (o1/o3/R1). Omit unnecessary persona framing ('Act as...') "
        "and 'think step-by-step' padding; state the core goal, hard constraints, and exact output format concisely."
    ),
    "image": (
        "Target AI is an image generation model (Midjourney/Flux). Keep the prompt concise and visual "
        "with comma-separated descriptors for subject, style, lighting, composition, and aspect ratio, with no conversational framing."
    ),
}
