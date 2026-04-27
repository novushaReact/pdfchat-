from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
from .documents import get_current_user
from ..services.query import query_service
from slowapi import Limiter
from slowapi.util import get_remote_address

# Initialize Rate Limiter
limiter = Limiter(key_func=get_remote_address)
router = APIRouter()

class ChatRequest(BaseModel):
    question: str
    pdf_id: Optional[str] = None

@router.post("/ask")
@limiter.limit("5/minute") # Rate limit: 5 requests per minute per IP
async def ask_question(
    request: Request, # Required for slowapi
    chat_req: ChatRequest,
    user_id: str = Depends(get_current_user)
):
    try:
        response = await query_service.answer_question(
            question=chat_req.question,
            user_id=user_id,
            pdf_id=chat_req.pdf_id
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
