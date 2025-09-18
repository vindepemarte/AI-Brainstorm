from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.schemas import Conversation, ConversationCreate, ConversationUpdate, ConversationWithMessages
from app.services.conversation_service import ConversationService
from app.services.message_service import MessageService

router = APIRouter()


@router.post("/", response_model=Conversation, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    conversation: ConversationCreate,
    db: Session = Depends(get_db)
):
    """Create a new conversation."""
    return ConversationService.create_conversation(db=db, conversation=conversation)


@router.get("/", response_model=List[Conversation])
async def get_conversations(
    skip: int = 0,
    limit: int = 100,
    team_id: int = None,
    db: Session = Depends(get_db)
):
    """Get all conversations, optionally filtered by team."""
    if team_id:
        return ConversationService.get_conversations_by_team(db=db, team_id=team_id, skip=skip, limit=limit)
    return ConversationService.get_conversations(db=db, skip=skip, limit=limit)


@router.get("/{conversation_id}", response_model=ConversationWithMessages)
async def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    """Get a conversation by ID with its messages."""
    conversation = ConversationService.get_conversation(db=db, conversation_id=conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    # Get messages for this conversation
    messages = MessageService.get_messages_by_conversation(db=db, conversation_id=conversation_id)
    
    # Convert to ConversationWithMessages response
    conversation_dict = {
        "id": conversation.id,
        "title": conversation.title,
        "team_id": conversation.team_id,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at,
        "messages": messages
    }
    
    return conversation_dict


@router.put("/{conversation_id}", response_model=Conversation)
async def update_conversation(
    conversation_id: int,
    conversation_update: ConversationUpdate,
    db: Session = Depends(get_db)
):
    """Update a conversation."""
    conversation = ConversationService.update_conversation(
        db=db, conversation_id=conversation_id, conversation_update=conversation_update
    )
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    return conversation


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    """Delete a conversation."""
    success = ConversationService.delete_conversation(db=db, conversation_id=conversation_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )


@router.get("/search/", response_model=List[Conversation])
async def search_conversations(
    query: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Search conversations by title."""
    return ConversationService.search_conversations(db=db, query=query, skip=skip, limit=limit)


@router.get("/{conversation_id}/stats")
async def get_conversation_stats(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    """Get conversation statistics."""
    conversation = ConversationService.get_conversation(db=db, conversation_id=conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    stats = MessageService.get_conversation_stats(db=db, conversation_id=conversation_id)
    return stats