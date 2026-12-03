from enum import Enum
from typing import List, Optional, Any
from pydantic import BaseModel, Field, ConfigDict


class CategoryEnum(str, Enum):
    GENERAL = "general"
    CODING = "coding"
    CONTENT_WRITING = "content_writing"
    EDUCATION = "education"
    RESEARCH = "research"
    IMAGE_GENERATION = "image_generation"


class ImprovementMode(str, Enum):
    RULE = "rule"
    AI = "ai"


class TargetModelEnum(str, Enum):
    GENERAL = "general"
    CHATGPT = "chatgpt"
    CLAUDE = "claude"
    GEMINI = "gemini"
    REASONING = "reasoning"
    IMAGE = "image"


class Signal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    label: str
    points: int
    max_points: int


class ParameterResultSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")
    score: int
    weight: float
    matched: List[Signal]
    missed: List[Signal]


class ScoresSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")
    clarity: ParameterResultSchema
    specificity: ParameterResultSchema
    context: ParameterResultSchema
    constraints: ParameterResultSchema
    output_format: ParameterResultSchema


class ConflictSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: str
    description: str
    evidence: List[str]


class MissingInfoItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: str
    label: str
    importance: str
    reason: str


class PlaceholderGuide(BaseModel):
    model_config = ConfigDict(extra="forbid")
    placeholder: str
    description: str
    example: Optional[str] = None


class ClarificationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    needs_clarification: bool
    critical_missing: List[str] = Field(default_factory=list)
    optional_missing: List[str] = Field(default_factory=list)
    recommended_features: List[str] = Field(default_factory=list)
    questions: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)


class EvaluateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: str = Field(..., description="Prompt text (1 to 5000 characters)")
    category: CategoryEnum = Field(default=CategoryEnum.GENERAL, description="Prompt category")
    target_model: TargetModelEnum = Field(default=TargetModelEnum.GENERAL, description="Target AI model family")


class EvaluateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    evaluation_id: int
    category: str
    target_model: str = "general"
    detected_intent: str = "general"
    overall_score: int
    label: str
    clarity_assessment: str = ""
    scores: ScoresSchema
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    conflicts: List[ConflictSchema]
    notices: List[str]
    missing_information: List[MissingInfoItem] = Field(default_factory=list)
    clarification: Optional[ClarificationResult] = None
    disclaimer: str


class EvaluationData(BaseModel):
    model_config = ConfigDict(extra="forbid")
    detected_intent: str = "general"
    overall_score: int
    label: str
    clarity_assessment: str = ""
    scores: ScoresSchema
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    conflicts: List[ConflictSchema]
    notices: List[str]
    missing_information: List[MissingInfoItem] = Field(default_factory=list)
    clarification: Optional[ClarificationResult] = None
    disclaimer: str


class DiffSegment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: str  # "equal" | "added" | "removed"
    text: str


class ImprovementChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: str
    description: str


class ImproveRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: str = Field(..., description="Prompt text")
    category: CategoryEnum = Field(default=CategoryEnum.GENERAL)
    target_model: TargetModelEnum = Field(default=TargetModelEnum.GENERAL)
    evaluation_id: Optional[int] = Field(default=None)
    mode: ImprovementMode = Field(default=ImprovementMode.RULE)


class ImproveResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    evaluation_id: int
    target_model: str = "general"
    detected_intent: str = "general"
    mode_requested: str
    mode_used: str
    model: Optional[str] = None
    fallback_reason: Optional[str] = None
    original_prompt: str
    improved_prompt: str
    changes: List[ImprovementChange]
    placeholders: List[str]
    placeholder_guides: List[PlaceholderGuide] = Field(default_factory=list)
    clarification: Optional[ClarificationResult] = None
    diff: List[DiffSegment]
    original_evaluation: EvaluationData
    improved_evaluation: EvaluationData
    disclaimer: str


class HistoryItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: int
    category: str
    target_model: str = "general"
    original_prompt: str
    improved_prompt: Optional[str] = None
    original_score: int
    improved_score: Optional[int] = None
    created_at: str


class HistoryListResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    total: int
    items: List[HistoryItem]


class HistoryDeleteResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    deleted: bool
    id: int


class OllamaStatus(BaseModel):
    model_config = ConfigDict(extra="forbid")
    available: bool
    model: str


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: str
    version: str
    ollama: OllamaStatus
