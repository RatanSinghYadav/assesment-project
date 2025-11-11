"""
Chat API endpoints
"""

from fastapi import APIRouter, HTTPException
from ..models.schemas import ChatMessage, ChatResponse
from ..agent.smart_agent import smart_agent
import uuid

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """
    Main chat endpoint

    Accepts user message and returns agent response
    """
    try:
        # Generate session ID if not provided
        session_id = message.session_id or str(uuid.uuid4())

        # Process message
        result = smart_agent.chat(session_id, message.message)

        return ChatResponse(
            response=result.get("response", "I'm having trouble responding right now."),
            session_id=session_id,
            intent=result.get("intent"),
            appointment_details=result.get("appointment_details")
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "appointment-scheduling-agent"}
