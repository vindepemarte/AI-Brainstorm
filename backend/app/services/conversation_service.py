from typing import List, Optional
from sqlalchemy.orm import Session
from app.db.models import Conversation as ConversationModel
from app.models.schemas import ConversationCreate, ConversationUpdate


class ConversationService:
    """Service class for Conversation CRUD operations."""

    @staticmethod
    def create_conversation(db: Session, conversation: ConversationCreate) -> ConversationModel:
        """Create a new conversation."""
        db_conversation = ConversationModel(**conversation.dict())
        db.add(db_conversation)
        db.commit()
        db.refresh(db_conversation)
        return db_conversation

    @staticmethod
    def get_conversation(db: Session, conversation_id: int) -> Optional[ConversationModel]:
        """Get a conversation by ID."""
        return db.query(ConversationModel).filter(ConversationModel.id == conversation_id).first()

    @staticmethod
    def get_conversations(db: Session, skip: int = 0, limit: int = 100) -> List[ConversationModel]:
        """Get all conversations with pagination."""
        return db.query(ConversationModel).order_by(ConversationModel.updated_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_conversations_by_team(db: Session, team_id: int, skip: int = 0, limit: int = 100) -> List[ConversationModel]:
        """Get conversations by team ID."""
        return db.query(ConversationModel).filter(
            ConversationModel.team_id == team_id
        ).order_by(ConversationModel.updated_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def update_conversation(db: Session, conversation_id: int, conversation_update: ConversationUpdate) -> Optional[ConversationModel]:
        """Update a conversation."""
        db_conversation = db.query(ConversationModel).filter(ConversationModel.id == conversation_id).first()
        if not db_conversation:
            return None
        
        update_data = conversation_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_conversation, field, value)
        
        db.commit()
        db.refresh(db_conversation)
        return db_conversation

    @staticmethod
    def delete_conversation(db: Session, conversation_id: int) -> bool:
        """Delete a conversation."""
        db_conversation = db.query(ConversationModel).filter(ConversationModel.id == conversation_id).first()
        if not db_conversation:
            return False
        
        db.delete(db_conversation)
        db.commit()
        return True

    @staticmethod
    def search_conversations(db: Session, query: str, skip: int = 0, limit: int = 100) -> List[ConversationModel]:
        """Search conversations by title."""
        return db.query(ConversationModel).filter(
            ConversationModel.title.contains(query)
        ).order_by(ConversationModel.updated_at.desc()).offset(skip).limit(limit).all()