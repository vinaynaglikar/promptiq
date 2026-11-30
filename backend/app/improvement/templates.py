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
