from pydantic import BaseModel, Field

class SummariseRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    max_bullets: int = Field(default=3, ge=1, le=10)

class SummariseResponse(BaseModel):
    summary: str
    model: str
    tokens_used: int
