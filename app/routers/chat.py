from fastapi import APIRouter, HTTPException
from groq import APIStatusError
from app.schema.chat import ChatResponse, ChatRequest
from app.services.ai import chatsvs, LLMServiceError


router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest):
    clean = request.message.strip()
    if not clean:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    try:
        return chatsvs(clean)
    except LLMServiceError as error:
        raise HTTPException(status_code=503, detail=str(error))    
    except APIStatusError:
        raise HTTPException(status_code=500, 
                            detail="AI service configuration error")
        