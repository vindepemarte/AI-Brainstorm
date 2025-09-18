"""
API endpoints for conversation export functionality.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import Literal

from app.db.database import get_db
# from app.services.export_service import ExportService

router = APIRouter()


@router.get("/conversations/{conversation_id}/export/summary")
def get_export_summary(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    """Get a summary of what would be exported for a conversation."""
    # For now, return a simple response since ExportService is async but db is sync
    return {
        "conversation_id": conversation_id,
        "message": "Export summary functionality needs async database setup"
    }


@router.get("/conversations/{conversation_id}/export/{format}")
def export_conversation(
    conversation_id: int,
    format: Literal["json", "markdown", "text"],
    pretty: bool = Query(True, description="Pretty format for JSON export"),
    db: Session = Depends(get_db)
):
    """Export conversation in specified format."""
    # For now, return a simple response since ExportService is async but db is sync
    return Response(
        content=f"Export functionality for {format} format needs async database setup",
        media_type="text/plain",
        headers={
            "Content-Disposition": f"attachment; filename=conversation_{conversation_id}.{format}"
        }
    )


@router.get("/conversations/{conversation_id}/export/{format}/preview")
def preview_export(
    conversation_id: int,
    format: Literal["json", "markdown", "text"],
    pretty: bool = Query(True, description="Pretty format for JSON export"),
    db: Session = Depends(get_db)
):
    """Preview conversation export without downloading."""
    return {
        "format": format,
        "conversation_id": conversation_id,
        "content": f"Preview functionality for {format} format needs async database setup",
        "preview": True
    }