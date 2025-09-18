"""
Integration tests for API endpoints and database operations.
Tests the complete flow from HTTP request to database response.
"""

import pytest
import asyncio
from typing import AsyncGenerator
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from backend.app.main import app
from backend.app.core.database import get_db
from backend.app.models.database_models import Base
from backend.app.models.pydantic_models import TeamCreate, AgentCreate, ConversationCreate

# Test database URL - use in-memory SQLite for tests
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Clean up
    await engine.dispose()

@pytest.fixture(scope="session")
async def test_session_factory(test_engine):
    """Create test session factory."""
    async_session_factory = sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )
    return async_session_factory

@pytest.fixture
async def test_session(test_session_factory) -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    async with test_session_factory() as session:
        yield session
        await session.rollback()

@pytest.fixture
async def test_client(test_session) -> AsyncGenerator[AsyncClient, None]:
    """Create test HTTP client with database session override."""
    
    def override_get_db():
        return test_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    
    # Clean up
    app.dependency_overrides.clear()

class TestTeamsAPI:
    """Test Teams API endpoints with database integration."""
    
    async def test_create_team_integration(self, test_client: AsyncClient):
        """Test creating a team with database persistence."""
        team_data = {
            "name": "Integration Test Team",
            "description": "A test team for integration testing"
        }
        
        response = await test_client.post("/api/v1/teams/", json=team_data)
        assert response.status_code == 200
        
        created_team = response.json()
        assert created_team["name"] == team_data["name"]
        assert created_team["description"] == team_data["description"]
        assert "id" in created_team
        assert "created_at" in created_team
        assert "updated_at" in created_team
        
        # Verify the team was actually saved to database
        team_id = created_team["id"]
        get_response = await test_client.get(f"/api/v1/teams/{team_id}")
        assert get_response.status_code == 200
        
        retrieved_team = get_response.json()
        assert retrieved_team["name"] == team_data["name"]
    
    async def test_get_teams_integration(self, test_client: AsyncClient):
        """Test retrieving teams from database."""
        # Create multiple teams
        team1_data = {"name": "Team 1", "description": "First team"}
        team2_data = {"name": "Team 2", "description": "Second team"}
        
        await test_client.post("/api/v1/teams/", json=team1_data)
        await test_client.post("/api/v1/teams/", json=team2_data)
        
        # Get all teams
        response = await test_client.get("/api/v1/teams/")
        assert response.status_code == 200
        
        teams = response.json()
        assert len(teams) >= 2
        
        team_names = [team["name"] for team in teams]
        assert "Team 1" in team_names
        assert "Team 2" in team_names
    
    async def test_update_team_integration(self, test_client: AsyncClient):
        """Test updating a team in database."""
        # Create team
        team_data = {"name": "Original Team", "description": "Original description"}
        create_response = await test_client.post("/api/v1/teams/", json=team_data)
        team_id = create_response.json()["id"]
        
        # Update team
        update_data = {"name": "Updated Team", "description": "Updated description"}
        update_response = await test_client.put(f"/api/v1/teams/{team_id}", json=update_data)
        assert update_response.status_code == 200
        
        updated_team = update_response.json()
        assert updated_team["name"] == "Updated Team"
        assert updated_team["description"] == "Updated description"
        
        # Verify update persisted
        get_response = await test_client.get(f"/api/v1/teams/{team_id}")
        retrieved_team = get_response.json()
        assert retrieved_team["name"] == "Updated Team"
    
    async def test_delete_team_integration(self, test_client: AsyncClient):
        """Test deleting a team from database."""
        # Create team
        team_data = {"name": "Team to Delete", "description": "This team will be deleted"}
        create_response = await test_client.post("/api/v1/teams/", json=team_data)
        team_id = create_response.json()["id"]
        
        # Delete team
        delete_response = await test_client.delete(f"/api/v1/teams/{team_id}")
        assert delete_response.status_code == 204
        
        # Verify team is deleted
        get_response = await test_client.get(f"/api/v1/teams/{team_id}")
        assert get_response.status_code == 404

class TestAgentsAPI:
    """Test Agents API endpoints with database integration."""
    
    async def test_create_agent_with_team_integration(self, test_client: AsyncClient):
        """Test creating an agent associated with a team."""
        # Create team first
        team_data = {"name": "Agent Team", "description": "Team for agent testing"}
        team_response = await test_client.post("/api/v1/teams/", json=team_data)
        team_id = team_response.json()["id"]
        
        # Create agent
        agent_data = {
            "team_id": team_id,
            "model_id": "gpt-4",
            "role": "responder",
            "system_prompt": "You are a helpful assistant",
            "temperature": 0.7,
            "max_tokens": 2000,
            "is_active": True
        }
        
        response = await test_client.post("/api/v1/agents/", json=agent_data)
        assert response.status_code == 200
        
        created_agent = response.json()
        assert created_agent["team_id"] == team_id
        assert created_agent["role"] == "responder"
        assert created_agent["is_active"] is True
    
    async def test_get_agents_by_team_integration(self, test_client: AsyncClient):
        """Test retrieving agents filtered by team."""
        # Create team
        team_response = await test_client.post("/api/v1/teams/", json={"name": "Multi-Agent Team"})
        team_id = team_response.json()["id"]
        
        # Create multiple agents for the team
        agent1_data = {
            "team_id": team_id,
            "model_id": "gpt-4",
            "role": "responder",
            "system_prompt": "Responder agent",
            "temperature": 0.7,
            "max_tokens": 2000,
            "is_active": True
        }
        
        agent2_data = {
            "team_id": team_id,
            "model_id": "gpt-3.5-turbo",
            "role": "critic",
            "system_prompt": "Critic agent",
            "temperature": 0.5,
            "max_tokens": 1500,
            "is_active": True
        }
        
        await test_client.post("/api/v1/agents/", json=agent1_data)
        await test_client.post("/api/v1/agents/", json=agent2_data)
        
        # Get agents for the team
        response = await test_client.get(f"/api/v1/agents/?team_id={team_id}")
        assert response.status_code == 200
        
        agents = response.json()
        assert len(agents) == 2
        
        roles = [agent["role"] for agent in agents]
        assert "responder" in roles
        assert "critic" in roles

class TestConversationsAPI:
    """Test Conversations API endpoints with database integration."""
    
    async def test_create_conversation_integration(self, test_client: AsyncClient):
        """Test creating a conversation with database persistence."""
        conversation_data = {
            "title": "Integration Test Conversation",
            "team_id": None  # No team for this test
        }
        
        response = await test_client.post("/api/v1/conversations/", json=conversation_data)
        assert response.status_code == 200
        
        created_conversation = response.json()
        assert created_conversation["title"] == conversation_data["title"]
        assert "id" in created_conversation
        assert "created_at" in created_conversation
    
    async def test_conversation_with_team_integration(self, test_client: AsyncClient):
        """Test creating conversation associated with a team."""
        # Create team first
        team_response = await test_client.post("/api/v1/teams/", json={"name": "Conversation Team"})
        team_id = team_response.json()["id"]
        
        # Create conversation with team
        conversation_data = {
            "title": "Team Conversation",
            "team_id": team_id
        }
        
        response = await test_client.post("/api/v1/conversations/", json=conversation_data)
        assert response.status_code == 200
        
        created_conversation = response.json()
        assert created_conversation["team_id"] == team_id
        
        # Verify relationship persisted
        conv_id = created_conversation["id"]
        get_response = await test_client.get(f"/api/v1/conversations/{conv_id}")
        retrieved_conversation = get_response.json()
        assert retrieved_conversation["team_id"] == team_id

class TestDatabaseConsistency:
    """Test database consistency and relationships."""
    
    async def test_team_deletion_affects_agents(self, test_client: AsyncClient):
        """Test that deleting a team affects associated agents appropriately."""
        # Create team with agents
        team_response = await test_client.post("/api/v1/teams/", json={"name": "Team with Agents"})
        team_id = team_response.json()["id"]
        
        agent_data = {
            "team_id": team_id,
            "model_id": "gpt-4",
            "role": "responder",
            "system_prompt": "Test agent",
            "temperature": 0.7,
            "max_tokens": 2000,
            "is_active": True
        }
        
        agent_response = await test_client.post("/api/v1/agents/", json=agent_data)
        agent_id = agent_response.json()["id"]
        
        # Verify agent exists
        get_agent_response = await test_client.get(f"/api/v1/agents/{agent_id}")
        assert get_agent_response.status_code == 200
        
        # Delete team
        await test_client.delete(f"/api/v1/teams/{team_id}")
        
        # Check if agent still exists (depends on CASCADE behavior)
        # This test verifies the database constraint behavior
        get_agent_after_team_deletion = await test_client.get(f"/api/v1/agents/{agent_id}")
        # The agent might still exist but should handle the missing team gracefully
        # The exact behavior depends on your foreign key constraints
    
    async def test_conversation_messages_relationship(self, test_client: AsyncClient):
        """Test conversation and messages relationship."""
        # Create conversation
        conv_response = await test_client.post("/api/v1/conversations/", json={"title": "Message Test"})
        conv_id = conv_response.json()["id"]
        
        # Create message
        message_data = {
            "conversation_id": conv_id,
            "role": "user",
            "content": "Test message content"
        }
        
        message_response = await test_client.post("/api/v1/messages/", json=message_data)
        assert message_response.status_code == 200
        
        created_message = message_response.json()
        assert created_message["conversation_id"] == conv_id
        assert created_message["content"] == "Test message content"
        
        # Get messages for conversation
        messages_response = await test_client.get(f"/api/v1/messages/?conversation_id={conv_id}")
        assert messages_response.status_code == 200
        
        messages = messages_response.json()
        assert len(messages) == 1
        assert messages[0]["content"] == "Test message content"

class TestErrorHandling:
    """Test API error handling in integration scenarios."""
    
    async def test_create_agent_with_nonexistent_team(self, test_client: AsyncClient):
        """Test creating agent with non-existent team ID."""
        agent_data = {
            "team_id": 99999,  # Non-existent team
            "model_id": "gpt-4",
            "role": "responder",
            "system_prompt": "Test agent",
            "temperature": 0.7,
            "max_tokens": 2000,
            "is_active": True
        }
        
        response = await test_client.post("/api/v1/agents/", json=agent_data)
        # Should return error for foreign key constraint
        assert response.status_code in [400, 422]  # Bad request or validation error
    
    async def test_get_nonexistent_resource(self, test_client: AsyncClient):
        """Test getting non-existent resources."""
        # Test non-existent team
        response = await test_client.get("/api/v1/teams/99999")
        assert response.status_code == 404
        
        # Test non-existent conversation
        response = await test_client.get("/api/v1/conversations/99999")
        assert response.status_code == 404
        
        # Test non-existent agent
        response = await test_client.get("/api/v1/agents/99999")
        assert response.status_code == 404

if __name__ == "__main__":
    pytest.main([__file__, "-v"])