from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from groq import APIStatusError
from app.services.ai import quiz, LLMServiceError
from app.schema.quiz import QuizRequest, QuizResponse


router = APIRouter(prefix="/quiz", tags=["quiz"])



@router.post("", response_model=QuizResponse)
def generate_quiz(request: QuizRequest):
    try:
        return quiz(request.Topic, request.num_questions)
    except LLMServiceError as error:
        raise HTTPException(status_code=503, detail=str(error))   
    except APIStatusError:
        raise HTTPException(status_code=500, 
                            detail="AI service configuration error")