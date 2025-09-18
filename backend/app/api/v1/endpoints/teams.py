from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.schemas import Team, TeamCreate, TeamUpdate, TeamWithAgents
from app.services.team_service import TeamService
from app.services.agent_service import AgentService

router = APIRouter()


@router.post("/", response_model=Team, status_code=status.HTTP_201_CREATED)
async def create_team(
    team: TeamCreate,
    db: Session = Depends(get_db)
):
    """Create a new team."""
    try:
        return TeamService.create_team(db=db, team=team)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[Team])
async def get_teams(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all teams."""
    return TeamService.get_teams(db=db, skip=skip, limit=limit)


@router.get("/{team_id}", response_model=TeamWithAgents)
async def get_team(
    team_id: int,
    db: Session = Depends(get_db)
):
    """Get a team by ID with its agents."""
    team = TeamService.get_team(db=db, team_id=team_id)
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Get agents for this team
    agents = AgentService.get_agents_by_team(db=db, team_id=team_id, active_only=False)
    
    # Convert to TeamWithAgents response
    team_dict = {
        "id": team.id,
        "name": team.name,
        "description": team.description,
        "created_at": team.created_at,
        "updated_at": team.updated_at,
        "agents": agents
    }
    
    return team_dict


@router.put("/{team_id}", response_model=Team)
async def update_team(
    team_id: int,
    team_update: TeamUpdate,
    db: Session = Depends(get_db)
):
    """Update a team."""
    try:
        team = TeamService.update_team(db=db, team_id=team_id, team_update=team_update)
        if not team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        return team
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_team(
    team_id: int,
    db: Session = Depends(get_db)
):
    """Delete a team."""
    success = TeamService.delete_team(db=db, team_id=team_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )


@router.get("/name/{team_name}", response_model=Team)
async def get_team_by_name(
    team_name: str,
    db: Session = Depends(get_db)
):
    """Get a team by name."""
    team = TeamService.get_team_by_name(db=db, name=team_name)
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    return team