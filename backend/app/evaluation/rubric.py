"""
PromptIQ Scoring Rubric Configuration.
Defines weights, thresholds, keyword lists, and signal identifiers.
"""

WEIGHTS = {
    "clarity": 0.25,
    "specificity": 0.20,
    "context": 0.20,
    "constraints": 0.15,
    "output_format": 0.20,
}

# Vague words list as specified in Appendix A
VAGUE_WORDS = [
    "something", "stuff", "things", "thing", "good", "nice",
    "better", "best", "some", "etc", "whatever", "anything",
    "somehow", "kind of", "sort of", "a bit"
]

# Imperative / action verbs for Clarity
IMPERATIVE_VERBS = [
    "write", "create", "explain", "generate", "summarize",
    "build", "analyze", "compare", "list", "translate",
    "fix", "debug", "design", "describe", "plan",
    "draft", "review", "convert", "calculate"
]

# Common English stop words
STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
    "below", "between", "both", "but", "by", "can't", "cannot", "could", "couldn't",
    "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during",
    "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't",
    "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here",
    "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i",
    "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", "it",
    "it's", "its", "itself", "let's", "me", "more", "most", "mustn't", "my",
    "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or",
    "other", "ought", "our", "ours", "ourselves", "out", "over", "own", "same",
    "shan't", "she", "she'd", "she'll", "she's", "should", "shouldn't", "so",
    "some", "such", "than", "that", "that's", "the", "their", "theirs", "them",
    "themselves", "then", "there", "there's", "these", "they", "they'd", "they'll",
    "they're", "they've", "this", "those", "through", "to", "too", "under",
    "until", "up", "very", "was", "wasn't", "we", "we'd", "we'll", "we're",
    "we've", "were", "weren't", "what", "what's", "when", "when's", "where",
    "where's", "which", "while", "who", "who's", "whom", "why", "why's", "with",
    "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've",
    "your", "yours", "yourself", "yourselves"
}

# Specificity patterns & keywords
AUDIENCE_KEYWORDS = [
    "for beginners", "for students", "target audience", "readers", "for developers",
    "for kids", "to a 10-year-old", "to a 5-year-old", "for children", "for senior",
    "for professionals", "for busy", "audience:", "intended audience", "for learners",
    "for toddlers", "for teens", "for adults", "for managers", "for clients"
]

SCOPE_DEPTH_KEYWORDS = [
    "detailed", "in-depth", "brief", "step-by-step", "high-level", "comprehensive",
    "exhaustive", "concise", "overview", "thorough", "deep dive", "summary",
    "in under", "at least", "no more than", "at most"
]

EXAMPLE_KEYWORDS = [
    "for example", "e.g.", "such as", "like this", "similar to", "an analogy",
    "simple analogy", "analogy", "sample", "use case", "walkthrough", "illustration"
]

# Category specific specificity keywords
CATEGORY_SPECIFICS = {
    "coding": [
        "python", "javascript", "typescript", "c++", "c#", "rust", "golang", "go",
        "java", "ruby", "php", "swift", "kotlin", "sql", "html", "css",
        "react", "vue", "angular", "fastapi", "django", "flask", "sqlite",
        "postgres", "mongodb", "node", "express", "next.js", "pytest", "docker"
    ],
    "content_writing": [
        "blog post", "blog", "email", "ad", "caption", "script", "newsletter",
        "article", "essay", "copy", "social media post", "press release",
        "story", "case study", "whitepaper", "landing page"
    ],
    "education": [
        "10-year-old", "5-year-old", "grade", "kindergarten", "beginner", "k-12",
        "undergraduate", "elementary", "middle school", "high school", "college",
        "learner level", "learning objective", "to understand", "learn", "teach",
        "curriculum", "lesson plan", "student"
    ],
    "research": [
        "recent", "since 20", "last 5 years", "last decade", "historical", "peer-reviewed",
        "cite", "citations", "sources", "bibliography", "references", "literature",
        "academic", "study", "empirical", "methodology", "meta-analysis"
    ],
    "image_generation": [
        "photorealistic", "cinematic", "wide-angle", "close-up", "macro", "portrait",
        "landscape", "isometric", "oil painting", "watercolor", "digital art", "3d render",
        "anime", "illustration", "lighting", "warm light", "volumetric", "fog",
        "golden hour", "dusk", "cyberpunk", "vaporwave", "minimalist", "palette",
        "blue and orange", "snowy", "foggy", "vibrant", "moody", "hyperrealistic",
        "unreal engine", "octane render"
    ]
}

# Context keywords
ROLE_KEYWORDS = [
    "act as", "you are a", "you are an", "as a", "as an", "role:", "pretend to be",
    "persona:"
]

BACKGROUND_KEYWORDS = [
    "i am", "i'm working on", "my project", "we are", "background:", "context:",
    "currently", "our team", "my company", "my goal", "the situation is"
]

IMAGE_BACKGROUND_KEYWORDS = [
    "in a", "at dusk", "at dawn", "at night", "during", "setting:", "surrounded by",
    "forest", "cabin", "room", "city", "street", "mountains", "studio", "background"
]

GOAL_KEYWORDS = [
    "so that", "in order to", "the goal is", "to help", "purpose", "because",
    "i need this for", "so bad data", "so it can", "to enable", "objective"
]

USE_CASE_KEYWORDS = [
    "for a blog", "for my class", "for an email", "for a presentation", "on linkedin",
    "for twitter", "for a rest api", "for a small bookstore", "for a website",
    "for production", "for youtube", "for an app"
]

# Constraints keywords
LENGTH_KEYWORDS = [
    "words", "lines", "sentences", "paragraphs", "slides", "pages", "characters",
    "short", "concise", "brief", "long", "under 60 lines", "under 50 words",
    "in under", "at least", "at most", "no more than", "limit to"
]

TONE_KEYWORDS = [
    "formal", "casual", "professional", "friendly", "persuasive", "humorous",
    "technical", "simple", "cinematic", "minimalist", "conversational",
    "academic", "authoritative", "enthusiastic", "serious", "witty", "concise"
]

INCLUSION_KEYWORDS = [
    "must include", "should include", "include", "make sure", "ensure",
    "be sure to", "type hints", "docstrings", "unit tests", "examples",
    "references", "citations", "headers", "with"
]

EXCLUSION_KEYWORDS = [
    "do not", "don't", "avoid", "without", "never", "exclude", "no text",
    "no people", "do not use", "omit", "disallow"
]

TECHNICAL_KEYWORDS = [
    "in python", "in javascript", "using fastapi", "using sqlite", "using pytest",
    "using react", "framework", "deadline", "budget", "reading level",
    "using", "version", "api", "standard"
]

# Output Format keywords
FORMAT_KEYWORDS = [
    "list", "bullet points", "numbered", "table", "json", "csv", "markdown",
    "paragraph", "paragraphs", "essay", "outline", "code block", "email",
    "report", "steps", "summary table", "short story", "story", "summary",
    "aspect ratio", "16:9", "4:3", "1:1", "9:16", "resolution", "4k", "8k",
    "high-res", "photo", "illustration", "painting"
]

STRUCTURE_KEYWORDS = [
    "sections", "headings", "heading", "title", "columns", "fields", "keys",
    "introduction", "conclusion", "subheadings", "bulleted explanation",
    "single python code block followed by", "followed by a"
]

ORDER_KEYWORDS = [
    "first", "then", "start with", "end with", "followed by",
    "in the following format", "step 1", "subsequently", "finally"
]
