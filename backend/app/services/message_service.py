from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.models import Message as MessageModel
from app.models.schemas import MessageCreate, MessageUpdate


class MessageService:
    """Service class for Message CRUD operations."""

    @staticmethod
    def create_message(db: Session, message: MessageCreate) -> MessageModel:
        """Create a new message."""
        db_message = MessageModel(**message.dict())
        db.add(db_message)
        db.commit()
        db.refresh(db_message)
        return db_message

    @staticmethod
    def get_message(db: Session, message_id: int) -> Optional[MessageModel]:
        """Get a message by ID."""
        return db.query(MessageModel).filter(MessageModel.id == message_id).first()

    @staticmethod
    def get_messages_by_conversation(db: Session, conversation_id: int, skip: int = 0, limit: int = 100) -> List[MessageModel]:
        """Get all messages for a conversation."""
        return db.query(MessageModel).filter(
            MessageModel.conversation_id == conversation_id
        ).order_by(MessageModel.created_at.asc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_messages(db: Session, skip: int = 0, limit: int = 100) -> List[MessageModel]:
        """Get all messages with pagination."""
        return db.query(MessageModel).order_by(MessageModel.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def update_message(db: Session, message_id: int, message_update: MessageUpdate) -> Optional[MessageModel]:
        """Update a message."""
        db_message = db.query(MessageModel).filter(MessageModel.id == message_id).first()
        if not db_message:
            return None
        
        update_data = message_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_message, field, value)
        
        db.commit()
        db.refresh(db_message)
        return db_message

    @staticmethod
    def delete_message(db: Session, message_id: int) -> bool:
        """Delete a message."""
        db_message = db.query(MessageModel).filter(MessageModel.id == message_id).first()
        if not db_message:
            return False
        
        db.delete(db_message)
        db.commit()
        return True

    @staticmethod
    def get_conversation_stats(db: Session, conversation_id: int) -> dict:
        """Get statistics for a conversation."""
        result = db.query(
            func.count(MessageModel.id).label('total_messages'),
            func.sum(MessageModel.token_count).label('total_tokens'),
            func.sum(MessageModel.cost).label('total_cost')
        ).filter(MessageModel.conversation_id == conversation_id).first()
        
        return {
            'total_messages': result.total_messages or 0,
            'total_tokens': result.total_tokens or 0,
            'total_cost': float(result.total_cost or 0)
        }

    @staticmethod
    def update_message_stats(db: Session, message_id: int, token_count: int, cost: float, trace_id: Optional[str] = None) -> Optional[MessageModel]:
        """Update message statistics."""
        db_message = db.query(MessageModel).filter(MessageModel.id == message_id).first()
        if not db_message:
            return None
        
        db_message.token_count = token_count
        db_message.cost = cost
        if trace_id:
            db_message.langsmith_trace_id = trace_id
        
        db.commit()
        db.refresh(db_message)
        return db_message