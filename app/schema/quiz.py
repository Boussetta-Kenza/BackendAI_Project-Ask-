from pydantic import BaseModel, Field

class QuizRequest(BaseModel):
    Topic: str = Field(..., min_length=1, max_length=2000)
    num_questions: int = Field(default=5, ge=1, le=10)

class QuizResponse(BaseModel):
    quiz: str
    model: str
    tokens_used: int