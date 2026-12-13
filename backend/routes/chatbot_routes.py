"""Agriculture chatbot API routes."""

from typing import Optional

from fastapi import APIRouter, Depends

from ..auth import get_current_user, get_optional_user
from ..models import ChatbotRequest, ChatbotResponse, UserPublic
from ..services.chatbot_service import answer_farmer_question, get_chat_history

router = APIRouter(prefix="/api/chatbot", tags=["AI Chatbot"])


@router.post("/ask", response_model=ChatbotResponse)
def ask_chatbot(
    payload: ChatbotRequest,
    current_user: Optional[UserPublic] = Depends(get_optional_user),
):
    """Answer agriculture questions in English or Kannada."""
    user_id = current_user.id if current_user else None
    return answer_farmer_question(
        message=payload.message, language=payload.language, user_id=user_id
    )


@router.get("/history")
def list_chat_history(current_user: UserPublic = Depends(get_current_user)):
    """Return saved chat history for the signed-in farmer."""
    return {"history": get_chat_history(current_user.id)}
