from typing import List, Optional, Any
from pydantic import BaseModel, ConfigDict


class ErrorDetail(BaseModel):
    model_config = ConfigDict(extra="allow")
    field: Optional[str] = None
    issue: Optional[str] = None


class ErrorBody(BaseModel):
    model_config = ConfigDict(extra="allow")
    code: str
    message: str
    details: Optional[List[ErrorDetail]] = None


class UnifiedErrorResponse(BaseModel):
    model_config = ConfigDict(extra="allow")
    error: ErrorBody
