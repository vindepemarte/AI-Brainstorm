import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from sqlalchemy.orm import Session
from app.services.team_service import TeamService
from app.services.agent_service import AgentService
from app.services.conversation_service import ConversationService
from app.services.message_service import MessageService
from app.models.schemas import TeamCreate, AgentCreate, ConversationCreate, MessageCreate


class TestTeamService:
    \"\"\"Test cases for TeamService.\"\"\"
    
    def test_create_team(self):
        \"\"\"Test team creation.\"\"\"
        # Mock database session
        mock_db = Mock(spec=Session)
        mock_team_model = Mock()
        mock_team_model.id = 1
        mock_team_model.name = \"Test Team\"
        
        # Mock the database operations
        mock_db.add.return_value = None
        mock_db.commit.return_value = None
        mock_db.refresh.return_value = None
        
        with patch('app.services.team_service.TeamModel') as mock_model:
            mock_model.return_value = mock_team_model
            
            team_data = TeamCreate(name=\"Test Team\", description=\"A test team\")
            result = TeamService.create_team(db=mock_db, team=team_data)
            
            assert result == mock_team_model
            mock_db.add.assert_called_once()
            mock_db.commit.assert_called_once()
            mock_db.refresh.assert_called_once_with(mock_team_model)
    
    def test_get_team(self):
        \"\"\"Test getting a team by ID.\"\"\"
        mock_db = Mock(spec=Session)
        mock_team = Mock()
        mock_team.id = 1
        
        mock_db.query.return_value.filter.return_value.first.return_value = mock_team
        
        result = TeamService.get_team(db=mock_db, team_id=1)
        assert result == mock_team
    
    def test_delete_team(self):
        \"\"\"Test team deletion.\"\"\"
        mock_db = Mock(spec=Session)
        mock_team = Mock()
        
        mock_db.query.return_value.filter.return_value.first.return_value = mock_team
        
        result = TeamService.delete_team(db=mock_db, team_id=1)
        
        assert result is True
        mock_db.delete.assert_called_once_with(mock_team)
        mock_db.commit.assert_called_once()


class TestAgentService:
    \"\"\"Test cases for AgentService.\"\"\"
    
    def test_create_agent(self):
        \"\"\"Test agent creation.\"\"\"
        mock_db = Mock(spec=Session)
        mock_agent_model = Mock()
        mock_agent_model.id = 1
        
        mock_db.add.return_value = None
        mock_db.commit.return_value = None
        mock_db.refresh.return_value = None
        
        with patch('app.services.agent_service.AgentModel') as mock_model:
            mock_model.return_value = mock_agent_model
            
            agent_data = AgentCreate(
                team_id=1,
                model_id=\"openai/gpt-4\",
                role=\"responder\",
                system_prompt=\"Test prompt\"
            )
            result = AgentService.create_agent(db=mock_db, agent=agent_data)
            
            assert result == mock_agent_model
    
    def test_get_agents_by_team(self):
        \"\"\"Test getting agents by team ID.\"\"\"
        mock_db = Mock(spec=Session)
        mock_agents = [Mock(), Mock()]
        
        mock_db.query.return_value.filter.return_value.filter.return_value.all.return_value = mock_agents
        
        result = AgentService.get_agents_by_team(db=mock_db, team_id=1)
        assert result == mock_agents


class TestConversationService:
    \"\"\"Test cases for ConversationService.\"\"\"
    
    def test_create_conversation(self):
        \"\"\"Test conversation creation.\"\"\"
        mock_db = Mock(spec=Session)
        mock_conversation_model = Mock()
        mock_conversation_model.id = 1
        
        mock_db.add.return_value = None
        mock_db.commit.return_value = None
        mock_db.refresh.return_value = None
        
        with patch('app.services.conversation_service.ConversationModel') as mock_model:
            mock_model.return_value = mock_conversation_model
            
            conversation_data = ConversationCreate(title=\"Test Conversation\")
            result = ConversationService.create_conversation(db=mock_db, conversation=conversation_data)
            
            assert result == mock_conversation_model
    
    def test_search_conversations(self):
        \"\"\"Test conversation search.\"\"\"
        mock_db = Mock(spec=Session)
        mock_conversations = [Mock(), Mock()]
        
        mock_db.query.return_value.filter.return_value.order_by.return_value.offset.return_value.limit.return_value.all.return_value = mock_conversations
        
        result = ConversationService.search_conversations(db=mock_db, query=\"test\")
        assert result == mock_conversations


class TestMessageService:
    \"\"\"Test cases for MessageService.\"\"\"
    
    def test_create_message(self):
        \"\"\"Test message creation.\"\"\"
        mock_db = Mock(spec=Session)
        mock_message_model = Mock()
        mock_message_model.id = 1
        
        mock_db.add.return_value = None
        mock_db.commit.return_value = None
        mock_db.refresh.return_value = None
        
        with patch('app.services.message_service.MessageModel') as mock_model:
            mock_model.return_value = mock_message_model
            
            message_data = MessageCreate(
                conversation_id=1,
                role=\"user\",
                content=\"Test message\"
            )
            result = MessageService.create_message(db=mock_db, message=message_data)
            
            assert result == mock_message_model
    
    def test_get_conversation_stats(self):
        \"\"\"Test getting conversation statistics.\"\"\"
        mock_db = Mock(spec=Session)
        mock_result = Mock()
        mock_result.total_messages = 5
        mock_result.total_tokens = 1000
        mock_result.total_cost = 0.05
        
        mock_db.query.return_value.filter.return_value.first.return_value = mock_result
        
        result = MessageService.get_conversation_stats(db=mock_db, conversation_id=1)
        
        expected = {
            'total_messages': 5,
            'total_tokens': 1000,
            'total_cost': 0.05
        }
        assert result == expected


@pytest.mark.asyncio
class TestWorkflowEngine:
    \"\"\"Test cases for workflow engine.\"\"\"
    
    async def test_workflow_execution(self):
        \"\"\"Test workflow execution.\"\"\"
        from app.services.workflow_engine import LangGraphWorkflowEngine
        from app.services.agent_factory import AgentTeam, Agent, AgentConfig
        
        # Create mock agents
        mock_agent_config = AgentConfig(
            role=\"responder\",
            model_id=\"openai/gpt-4\",
            system_prompt=\"Test prompt\"
        )
        mock_agent = Agent(config=mock_agent_config)
        
        # Mock the generate_response method
        mock_agent.generate_response = AsyncMock(return_value={
            \"response\": \"Test response\",
            \"total_tokens\": 100,
            \"cost\": 0.01,
            \"agent_role\": \"responder\"
        })
        
        mock_team = AgentTeam([mock_agent])
        
        engine = LangGraphWorkflowEngine()
        
        # Mock the workflow graph execution
        with patch.object(engine, 'workflow_graph') as mock_graph:
            mock_graph.ainvoke = AsyncMock(return_value={
                \"final_response\": {\"response\": \"Final test response\"},
                \"agent_responses\": [{
                    \"response\": \"Test response\",
                    \"total_tokens\": 100,
                    \"cost\": 0.01,
                    \"agent_role\": \"responder\"
                }],
                \"iteration_count\": 1,
                \"metadata\": {}
            })
            
            result = await engine.execute_collaboration(
                user_message=\"Test message\",
                agent_team=mock_team
            )
            
            assert result.final_response == \"Final test response\"
            assert result.total_tokens == 100
            assert result.total_cost == 0.01
            assert result.iterations_performed == 1


@pytest.mark.asyncio
class TestLLMService:
    \"\"\"Test cases for LLM service.\"\"\"
    
    async def test_generate_response(self):
        \"\"\"Test LLM response generation.\"\"\"
        from app.services.llm_service import LLMService
        
        service = LLMService()
        
        # Mock the OpenRouter LLM
        with patch('app.services.llm_service.OpenRouterLLM') as mock_llm_class:
            mock_llm = Mock()
            mock_llm.ainvoke = AsyncMock(return_value=\"Test response\")
            mock_llm.get_num_tokens.return_value = 50
            mock_llm.calculate_cost.return_value = 0.005
            mock_llm_class.return_value = mock_llm
            
            result = await service.generate_response(
                model_id=\"openai/gpt-4\",
                system_prompt=\"Test prompt\",
                user_message=\"Test message\"
            )
            
            assert result[\"response\"] == \"Test response\"
            assert result[\"total_tokens\"] == 100  # input + output
            assert result[\"cost\"] == 0.005


if __name__ == \"__main__\":
    pytest.main([__file__])