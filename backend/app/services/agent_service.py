from typing import List, Optional
from sqlalchemy.orm import Session
from app.db.models import Agent as AgentModel
from app.models.schemas import AgentCreate, AgentUpdate


class AgentService:
    """Service class for Agent CRUD operations."""

    @staticmethod
    def create_agent(db: Session, agent: AgentCreate) -> AgentModel:
        """Create a new agent."""
        db_agent = AgentModel(**agent.dict())
        db.add(db_agent)
        db.commit()
        db.refresh(db_agent)
        return db_agent

    @staticmethod
    def get_agent(db: Session, agent_id: int) -> Optional[AgentModel]:
        """Get an agent by ID."""
        return db.query(AgentModel).filter(AgentModel.id == agent_id).first()

    @staticmethod
    def get_agents_by_team(db: Session, team_id: int, active_only: bool = True) -> List[AgentModel]:
        """Get all agents for a team."""
        query = db.query(AgentModel).filter(AgentModel.team_id == team_id)
        if active_only:
            query = query.filter(AgentModel.is_active == True)
        return query.all()

    @staticmethod
    def get_agents_by_role(db: Session, team_id: int, role: str) -> List[AgentModel]:
        """Get agents by role within a team."""
        return db.query(AgentModel).filter(
            AgentModel.team_id == team_id,
            AgentModel.role == role,
            AgentModel.is_active == True
        ).all()

    @staticmethod
    def get_agents(db: Session, skip: int = 0, limit: int = 100) -> List[AgentModel]:
        """Get all agents with pagination."""
        return db.query(AgentModel).offset(skip).limit(limit).all()

    @staticmethod
    def update_agent(db: Session, agent_id: int, agent_update: AgentUpdate) -> Optional[AgentModel]:
        """Update an agent."""
        db_agent = db.query(AgentModel).filter(AgentModel.id == agent_id).first()
        if not db_agent:
            return None
        
        update_data = agent_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_agent, field, value)
        
        db.commit()
        db.refresh(db_agent)
        return db_agent

    @staticmethod
    def delete_agent(db: Session, agent_id: int) -> bool:
        """Delete an agent."""
        db_agent = db.query(AgentModel).filter(AgentModel.id == agent_id).first()
        if not db_agent:
            return False
        
        db.delete(db_agent)
        db.commit()
        return True

    @staticmethod
    def deactivate_agent(db: Session, agent_id: int) -> Optional[AgentModel]:
        """Deactivate an agent instead of deleting."""
        db_agent = db.query(AgentModel).filter(AgentModel.id == agent_id).first()
        if not db_agent:
            return None
        
        db_agent.is_active = False
        db.commit()
        db.refresh(db_agent)
        return db_agent