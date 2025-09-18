from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.services.workflow_engine import workflow_engine, WorkflowResult
from app.services.agent_factory import AgentTeam, Agent, agent_factory
from app.services.agent_service import AgentService
from app.services.conversation_service import ConversationService
from app.services.message_service import MessageService
from app.models.schemas import CollaborationRequest, CollaborationResponse, AgentResponse, MessageCreate
from app.core.config import settings
import uuid
from decimal import Decimal


class CollaborationService:
    """Service for orchestrating multi-agent collaboration."""
    
    @staticmethod
    async def execute_collaboration(
        db: Session,
        request: CollaborationRequest
    ) -> CollaborationResponse:
        """Execute a collaboration workflow."""
        
        # Validate conversation exists
        conversation = ConversationService.get_conversation(db=db, conversation_id=request.conversation_id)
        if not conversation:
            raise ValueError("Conversation not found")
        
        # Get team agents
        team_id = request.team_id or conversation.team_id
        if not team_id:
            raise ValueError("No team specified for collaboration")
        
        agent_models = AgentService.get_agents_by_team(db=db, team_id=team_id, active_only=True)
        if not agent_models:
            raise ValueError("No active agents found in team")
        
        # Create agent team
        agents = [agent_factory.create_agent_from_db(agent_model) for agent_model in agent_models]
        agent_team = AgentTeam(agents)
        
        # Validate required roles
        required_roles = ["responder"]
        for role in required_roles:
            if not agent_team.has_role(role):
                raise ValueError(f"Team missing required role: {role}")
        
        # Generate trace ID
        trace_id = str(uuid.uuid4())
        
        # Execute workflow
        result = await workflow_engine.execute_collaboration(
            user_message=request.message,
            agent_team=agent_team,
            max_iterations=request.max_iterations,
            trace_id=trace_id
        )
        
        # Store user message
        user_message = MessageCreate(
            conversation_id=request.conversation_id,
            role="user",
            content=request.message
        )
        MessageService.create_message(db=db, message=user_message)
        
        # Store assistant response
        assistant_message = MessageCreate(
            conversation_id=request.conversation_id,
            role="assistant",
            content=result.final_response,
            agent_id=None,  # Multiple agents contributed
            metadata_json=str(result.metadata) if result.metadata else None
        )
        db_message = MessageService.create_message(db=db, message=assistant_message)
        
        # Update message with stats
        MessageService.update_message_stats(
            db=db,
            message_id=db_message.id,
            token_count=result.total_tokens,
            cost=result.total_cost,
            trace_id=trace_id
        )
        
        # Prepare response
        agent_responses = []
        for agent_resp in result.agent_responses:
            agent_responses.append(AgentResponse(
                agent_role=agent_resp.get("agent_role", "unknown"),
                content=agent_resp.get("response", ""),
                token_count=agent_resp.get("total_tokens", 0),
                cost=Decimal(str(agent_resp.get("cost", 0.0))),
                model_id=agent_resp.get("model_id", "")
            ))
        
        # Generate trace URL if LangSmith is configured
        trace_url = None
        if settings.LANGSMITH_TRACING and trace_id:
            trace_url = f"https://smith.langchain.com/projects/{settings.LANGSMITH_PROJECT}/traces/{trace_id}"
        
        return CollaborationResponse(
            message_id=db_message.id,
            final_response=result.final_response,
            agent_responses=agent_responses,
            trace_id=trace_id,
            trace_url=trace_url,
            iterations_performed=result.iterations_performed,
            total_tokens=result.total_tokens,
            total_cost=Decimal(str(result.total_cost))
        )
    
    @staticmethod
    async def quick_response(
        db: Session,
        conversation_id: int,
        message: str,
        model_id: Optional[str] = None
    ) -> CollaborationResponse:
        """Generate a quick response without full collaboration workflow."""
        
        # Validate conversation exists
        conversation = ConversationService.get_conversation(db=db, conversation_id=conversation_id)
        if not conversation:
            raise ValueError("Conversation not found")
        
        # Use default model if not specified
        model = model_id or settings.DEFAULT_MODEL
        
        # Create a simple agent configuration
        config = agent_factory.create_agent_config("responder", model)
        from app.services.agent_factory import Agent
        agent = Agent(config)
        
        # Generate response
        result = await agent.generate_response(message)
        
        # Store user message
        user_message = MessageCreate(
            conversation_id=conversation_id,
            role="user",
            content=message
        )
        MessageService.create_message(db=db, message=user_message)
        
        # Store assistant response
        assistant_message = MessageCreate(
            conversation_id=conversation_id,
            role="assistant",
            content=result["response"]
        )
        db_message = MessageService.create_message(db=db, message=assistant_message)
        
        # Update message with stats
        MessageService.update_message_stats(
            db=db,
            message_id=db_message.id,
            token_count=result["total_tokens"],
            cost=result["cost"]
        )
        
        # Prepare response
        agent_response = AgentResponse(
            agent_role="responder",
            content=result["response"],
            token_count=result["total_tokens"],
            cost=Decimal(str(result["cost"])),
            model_id=result["model_id"]
        )
        
        return CollaborationResponse(
            message_id=db_message.id,
            final_response=result["response"],
            agent_responses=[agent_response],
            trace_id=None,
            trace_url=None,
            iterations_performed=1,
            total_tokens=result["total_tokens"],
            total_cost=Decimal(str(result["cost"]))
        )