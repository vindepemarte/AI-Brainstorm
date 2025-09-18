from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.schemas import Message, MessageCreate, MessageUpdate
from app.services.message_service import MessageService

router = APIRouter()


@router.post("/", response_model=Message, status_code=status.HTTP_201_CREATED)
async def create_message(
    message: MessageCreate,
    db: Session = Depends(get_db)
):
    """Create a new message."""
    return MessageService.create_message(db=db, message=message)


@router.get("/", response_model=List[Message])
async def get_messages(
    skip: int = 0,
    limit: int = 100,
    conversation_id: int = None,
    db: Session = Depends(get_db)
):
    """Get all messages, optionally filtered by conversation."""
    if conversation_id:
        return MessageService.get_messages_by_conversation(
            db=db, conversation_id=conversation_id, skip=skip, limit=limit
        )
    return MessageService.get_messages(db=db, skip=skip, limit=limit)


@router.get("/{message_id}", response_model=Message)
async def get_message(
    message_id: int,
    db: Session = Depends(get_db)
):
    """Get a message by ID."""
    message = MessageService.get_message(db=db, message_id=message_id)
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    return message


@router.put("/{message_id}", response_model=Message)
async def update_message(
    message_id: int,
    message_update: MessageUpdate,
    db: Session = Depends(get_db)
):
    """Update a message."""
    message = MessageService.update_message(
        db=db, message_id=message_id, message_update=message_update
    )
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    return message


@router.delete("/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_message(
    message_id: int,
    db: Session = Depends(get_db)
):
    """Delete a message."""
    success = MessageService.delete_message(db=db, message_id=message_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )


@router.patch("/{message_id}/stats", response_model=Message)
async def update_message_stats(
    message_id: int,
    token_count: int,
    cost: float,
    trace_id: str = None,
    db: Session = Depends(get_db)
):
    """Update message statistics."""
    message = MessageService.update_message_stats(
        db=db, message_id=message_id, token_count=token_count, cost=cost, trace_id=trace_id
    )
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    return message