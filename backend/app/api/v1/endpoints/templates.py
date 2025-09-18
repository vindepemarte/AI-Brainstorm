from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Optional

from app.db.database import get_db
from app.services.template_system import template_system
from app.models.schemas import Team

router = APIRouter()


@router.get("/")
async def get_available_templates():
    """Get all available team templates."""
    return template_system.get_available_templates()


@router.get("/{template_id}")
async def get_template(template_id: str):
    """Get a specific template by ID."""
    template = template_system.get_template(template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    return template


@router.post("/{template_id}/create-team", response_model=Team)
async def create_team_from_template(
    template_id: str,
    team_name: Optional[str] = None,
    model_override: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Create a team from a template."""
    try:
        team_id = await template_system.create_team_from_template(
            db=db,
            template_id=template_id,
            team_name_override=team_name,
            model_override=model_override
        )
        
        if not team_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Template not found"
            )
        
        # Return the created team
        from app.services.team_service import TeamService
        team = TeamService.get_team(db=db, team_id=team_id)
        return team
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create team from template: {str(e)}"
        )


@router.post("/{template_id}/customize")
async def customize_template(
    template_id: str,
    customizations: Dict
):
    """Customize a template with user preferences."""
    customized = template_system.customize_template(template_id, customizations)
    if not customized:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    return customized