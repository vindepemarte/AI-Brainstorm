from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.db.models import Team as TeamModel
from app.models.schemas import TeamCreate, TeamUpdate


class TeamService:
    """Service class for Team CRUD operations."""

    @staticmethod
    def create_team(db: Session, team: TeamCreate) -> TeamModel:
        """Create a new team."""
        db_team = TeamModel(**team.dict())
        try:
            db.add(db_team)
            db.commit()
            db.refresh(db_team)
            return db_team
        except IntegrityError:
            db.rollback()
            raise ValueError(f"Team with name '{team.name}' already exists")

    @staticmethod
    def get_team(db: Session, team_id: int) -> Optional[TeamModel]:
        """Get a team by ID."""
        return db.query(TeamModel).filter(TeamModel.id == team_id).first()

    @staticmethod
    def get_team_by_name(db: Session, name: str) -> Optional[TeamModel]:
        """Get a team by name."""
        return db.query(TeamModel).filter(TeamModel.name == name).first()

    @staticmethod
    def get_teams(db: Session, skip: int = 0, limit: int = 100) -> List[TeamModel]:
        """Get all teams with pagination."""
        return db.query(TeamModel).offset(skip).limit(limit).all()

    @staticmethod
    def update_team(db: Session, team_id: int, team_update: TeamUpdate) -> Optional[TeamModel]:
        """Update a team."""
        db_team = db.query(TeamModel).filter(TeamModel.id == team_id).first()
        if not db_team:
            return None
        
        update_data = team_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_team, field, value)
        
        try:
            db.commit()
            db.refresh(db_team)
            return db_team
        except IntegrityError:
            db.rollback()
            if "name" in update_data:
                raise ValueError(f"Team with name '{update_data['name']}' already exists")
            raise

    @staticmethod
    def delete_team(db: Session, team_id: int) -> bool:
        """Delete a team."""
        db_team = db.query(TeamModel).filter(TeamModel.id == team_id).first()
        if not db_team:
            return False
        
        db.delete(db_team)
        db.commit()
        return True