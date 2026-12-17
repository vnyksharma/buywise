
import json
import threading
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.agents.ai_agent import ask_buywise
from backend.agents.conversation_memory import conversation_memory
from backend.auth.routes import get_current_user, get_db
from backend.database.models import (
    User,
    ChatConversation,
    ChatMessage
)


router = APIRouter(
    prefix="/ai",
    tags=["BuyWise AI Chat"]
)

memory_lock = threading.RLock()


class ChatRequest(BaseModel):
    message: str
    conversation_id: int


@router.post("/conversations")
def create_conversation(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = ChatConversation(
        user_id=current_user.id,
        title="New Conversation"
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return {
        "id": conversation.id,
        "title": conversation.title,
        "created_at": conversation.created_at.isoformat()
    }


@router.post("/chat")
def chat_with_ai(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    conversation = db.query(ChatConversation).filter(
        ChatConversation.id == request.conversation_id,
        ChatConversation.user_id == current_user.id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    try:
        user_message = ChatMessage(
            conversation_id=conversation.id,
            role="user",
            content=request.message
        )

        db.add(user_message)

        if conversation.title == "New Conversation":
            conversation.title = request.message[:60]

        conversation.updated_at = datetime.now(timezone.utc)
        db.commit()

        saved_context = db.query(ChatMessage).filter(
            ChatMessage.conversation_id == conversation.id,
            ChatMessage.role == "__context__"
        ).order_by(
            ChatMessage.id.desc()
        ).first()

        with memory_lock:

            if saved_context:
                try:
                    context_data = json.loads(saved_context.content)
                    conversation_memory.load_context(context_data)

                except (json.JSONDecodeError, TypeError):
                    conversation_memory.clear()

            else:
                conversation_memory.clear()

            answer = ask_buywise(request.message)

            updated_context = conversation_memory.get_context()

        assistant_message = ChatMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=answer
        )

        context_message = ChatMessage(
            conversation_id=conversation.id,
            role="__context__",
            content=json.dumps(updated_context, default=str)
        )

        db.add(assistant_message)
        db.add(context_message)

        conversation.updated_at = datetime.now(timezone.utc)
        db.commit()

        return {
            "conversation_id": conversation.id,
            "question": request.message,
            "answer": answer
        }

    except Exception as error:
        db.rollback()

        if isinstance(error, HTTPException):
            raise

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/conversations")
def get_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    conversations = db.query(ChatConversation).filter(
        ChatConversation.user_id == current_user.id
    ).order_by(
        ChatConversation.updated_at.desc()
    ).all()

    return [
        {
            "id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at.isoformat(),
            "updated_at": conversation.updated_at.isoformat()
        }
        for conversation in conversations
    ]


@router.get("/conversations/{conversation_id}/messages")
def get_conversation_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    conversation = db.query(ChatConversation).filter(
        ChatConversation.id == conversation_id,
        ChatConversation.user_id == current_user.id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    messages = db.query(ChatMessage).filter(
        ChatMessage.conversation_id == conversation_id,
        ChatMessage.role.in_(["user", "assistant"])
    ).order_by(
        ChatMessage.id.asc()
    ).all()

    return {
        "conversation_id": conversation.id,
        "messages": [
            {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at.isoformat()
            }
            for message in messages
        ]
    }
