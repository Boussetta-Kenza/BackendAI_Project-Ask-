from fastapi import APIRouter, HTTPException
from groq import APIStatusError
from app.services.ai import summarise, LLMServiceError
from app.schema.summarise import SummariseRequest, SummariseResponse


router = APIRouter(prefix="/summarise", tags=["summarise"])


@router.post("", response_model=SummariseResponse)
def summarise_text(request: SummariseRequest):
    try:
        return summarise(request.text, request.max_bullets)
    except LLMServiceError as error:
        raise HTTPException(status_code=503, detail=str(error))   
    except APIStatusError:
        raise HTTPException(status_code=500, 
                            detail="AI service configuration error")
