from fastapi import APIRouter
from app.api.v1.endpoints import teams, agents, conversations, messages, collaborate, templates, export, models

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(models.router, prefix="/models", tags=["models"])
api_router.include_router(teams.router, prefix="/teams", tags=["teams"])
api_router.include_router(agents.router, prefix="/agents", tags=["agents"])
api_router.include_router(conversations.router, prefix="/conversations", tags=["conversations"])
api_router.include_router(messages.router, prefix="/messages", tags=["messages"])
api_router.include_router(collaborate.router, prefix="/collaborate", tags=["collaboration"])
api_router.include_router(templates.router, prefix="/templates", tags=["templates"])
api_router.include_router(export.router, prefix="/export", tags=["export"])