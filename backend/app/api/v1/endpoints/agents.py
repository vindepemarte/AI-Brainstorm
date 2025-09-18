from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.schemas import Agent, AgentCreate, AgentUpdate
from app.services.agent_service import AgentService

router = APIRouter()


@router.post("/", response_model=Agent, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent: AgentCreate,
    db: Session = Depends(get_db)
):
    """Create a new agent."""
    return AgentService.create_agent(db=db, agent=agent)


@router.get("/", response_model=List[Agent])
async def get_agents(
    skip: int = 0,
    limit: int = 100,
    team_id: int = None,
    db: Session = Depends(get_db)
):
    """Get all agents, optionally filtered by team."""
    if team_id:
        return AgentService.get_agents_by_team(db=db, team_id=team_id, active_only=False)
    return AgentService.get_agents(db=db, skip=skip, limit=limit)


@router.get("/{agent_id}", response_model=Agent)
async def get_agent(
    agent_id: int,
    db: Session = Depends(get_db)
):
    """Get an agent by ID."""
    agent = AgentService.get_agent(db=db, agent_id=agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    return agent


@router.put("/{agent_id}", response_model=Agent)
async def update_agent(
    agent_id: int,
    agent_update: AgentUpdate,
    db: Session = Depends(get_db)
):
    """Update an agent."""
    agent = AgentService.update_agent(db=db, agent_id=agent_id, agent_update=agent_update)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    return agent


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: int,
    db: Session = Depends(get_db)
):
    """Delete an agent."""
    success = AgentService.delete_agent(db=db, agent_id=agent_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )


@router.patch("/{agent_id}/deactivate", response_model=Agent)
async def deactivate_agent(
    agent_id: int,
    db: Session = Depends(get_db)
):
    """Deactivate an agent."""
    agent = AgentService.deactivate_agent(db=db, agent_id=agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    return agent