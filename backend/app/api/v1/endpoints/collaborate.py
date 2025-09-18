from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional

from app.db.database import get_db
from app.models.schemas import CollaborationRequest, CollaborationResponse, QuickCollaborationRequest
from app.services.collaboration_service import CollaborationService

router = APIRouter()


@router.post("/", response_model=CollaborationResponse)
async def collaborate(
    request: CollaborationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Execute multi-agent collaboration workflow."""
    try:
        result = await CollaborationService.execute_collaboration(db=db, request=request)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Collaboration failed: {str(e)}"
        )


@router.post("/quick", response_model=CollaborationResponse)
async def quick_collaborate(
    request: QuickCollaborationRequest,
    db: Session = Depends(get_db)
):
    """Generate a quick response without full collaboration workflow."""
    try:
        result = await CollaborationService.quick_response(
            db=db,
            conversation_id=request.conversation_id,
            message=request.message,
            model_id=request.model_id
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Quick collaboration failed: {str(e)}"
        )