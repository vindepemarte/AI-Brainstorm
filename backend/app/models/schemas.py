from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


# Base schemas
class TeamBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class TeamCreate(TeamBase):
    pass


class TeamUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class Team(TeamBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Agent schemas
class AgentBase(BaseModel):
    model_id: str = Field(..., min_length=1, max_length=255)
    role: str = Field(..., min_length=1, max_length=100)
    system_prompt: str = Field(..., min_length=1)
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(1000, ge=1, le=8000)
    is_active: Optional[bool] = True


class AgentCreate(AgentBase):
    team_id: int


class AgentUpdate(BaseModel):
    model_id: Optional[str] = Field(None, min_length=1, max_length=255)
    role: Optional[str] = Field(None, min_length=1, max_length=100)
    system_prompt: Optional[str] = Field(None, min_length=1)
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1, le=8000)
    is_active: Optional[bool] = None


class Agent(AgentBase):
    id: int
    team_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Conversation schemas
class ConversationBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)


class ConversationCreate(ConversationBase):
    team_id: Optional[int] = None


class ConversationUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    team_id: Optional[int] = None


class Conversation(ConversationBase):
    id: int
    team_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Message schemas
class MessageBase(BaseModel):
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str = Field(..., min_length=1)


class MessageCreate(MessageBase):
    conversation_id: int
    agent_id: Optional[int] = None
    metadata_json: Optional[str] = None


class MessageUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1)
    metadata_json: Optional[str] = None


class Message(MessageBase):
    id: int
    conversation_id: int
    agent_id: Optional[int] = None
    token_count: int = 0
    cost: Decimal = Decimal("0.0")
    langsmith_trace_id: Optional[str] = None
    metadata_json: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Collaboration schemas
class CollaborationRequest(BaseModel):
    conversation_id: int
    message: str = Field(..., min_length=1)
    team_id: Optional[int] = None
    max_iterations: Optional[int] = Field(3, ge=1, le=10)


class QuickCollaborationRequest(BaseModel):
    conversation_id: int
    message: str = Field(..., min_length=1)
    model_id: Optional[str] = None


class AgentResponse(BaseModel):
    agent_role: str
    content: str
    token_count: int
    cost: Decimal
    model_id: str


class CollaborationResponse(BaseModel):
    message_id: int
    final_response: str
    agent_responses: List[AgentResponse]
    trace_id: Optional[str] = None
    trace_url: Optional[str] = None
    iterations_performed: int
    total_tokens: int
    total_cost: Decimal


# Team with agents schema
class TeamWithAgents(Team):
    agents: List[Agent] = []


# Conversation with messages schema
class ConversationWithMessages(Conversation):
    messages: List[Message] = []


# WebSocket message schemas
class WebSocketMessage(BaseModel):
    type: str  # 'status', 'response', 'error', 'complete'
    data: dict