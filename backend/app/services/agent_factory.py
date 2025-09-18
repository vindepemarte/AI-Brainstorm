from typing import Dict, List, Optional
from dataclasses import dataclass
from app.db.models import Agent as AgentModel
from app.services.llm_service import llm_service


@dataclass
class AgentConfig:
    """Configuration for an AI agent."""
    role: str
    model_id: str
    system_prompt: str
    temperature: float = 0.7
    max_tokens: int = 1000
    is_active: bool = True


class AgentFactory:
    """Factory for creating and configuring AI agents."""
    
    # Default system prompts for different agent roles
    DEFAULT_PROMPTS = {
        "responder": """You are a helpful AI assistant responding to user queries. 
        Provide comprehensive, accurate, and well-structured responses. 
        Focus on being informative while maintaining clarity and readability.""",
        
        "critic": """You are a critical evaluator of AI responses. Your role is to:
        1. Analyze the quality, accuracy, and completeness of responses
        2. Identify potential issues, biases, or missing information
        3. Rate the response on a scale of 1-10 based on helpfulness and accuracy
        4. Provide specific feedback for improvement
        
        Format your critique as:
        Score: [1-10]
        Strengths: [List key strengths]
        Weaknesses: [List areas for improvement]
        Suggestions: [Specific improvement recommendations]""",
        
        "refiner": """You are a response refiner. Your role is to:
        1. Take an initial response and critique feedback
        2. Create an improved version that addresses the identified issues
        3. Enhance clarity, accuracy, and completeness
        4. Maintain the original intent while improving quality
        
        Focus on making the response more helpful, accurate, and comprehensive.""",
        
        "synthesizer": """You are a synthesis agent. Your role is to:
        1. Review multiple responses and critiques from other agents
        2. Combine the best elements from different responses
        3. Create a final, polished response that incorporates improvements
        4. Ensure the final output is coherent, comprehensive, and of high quality
        
        Create a unified response that leverages the strengths of all inputs."""
    }
    
    @classmethod
    def create_agent_config(
        self,
        role: str,
        model_id: str,
        custom_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> AgentConfig:
        """Create an agent configuration."""
        system_prompt = custom_prompt or self.DEFAULT_PROMPTS.get(role, self.DEFAULT_PROMPTS["responder"])
        
        return AgentConfig(
            role=role,
            model_id=model_id,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )
    
    @classmethod
    def create_agent_from_db(cls, agent_model: AgentModel) -> "Agent":
        """Create an agent instance from database model."""
        config = AgentConfig(
            role=agent_model.role,
            model_id=agent_model.model_id,
            system_prompt=agent_model.system_prompt,
            temperature=float(agent_model.temperature),
            max_tokens=agent_model.max_tokens,
            is_active=agent_model.is_active
        )
        return Agent(config=config, agent_id=agent_model.id)
    
    @classmethod
    def create_default_team(cls, model_id: str = None) -> List[AgentConfig]:
        """Create a default team configuration."""
        from app.core.config import settings
        default_model = model_id or settings.DEFAULT_MODEL
        
        return [
            cls.create_agent_config("responder", default_model, temperature=0.7),
            cls.create_agent_config("critic", default_model, temperature=0.3),
            cls.create_agent_config("refiner", default_model, temperature=0.7),
            cls.create_agent_config("synthesizer", default_model, temperature=0.5)
        ]


class Agent:
    """AI Agent class for handling LLM interactions."""
    
    def __init__(self, config: AgentConfig, agent_id: Optional[int] = None):
        self.config = config
        self.agent_id = agent_id
    
    async def generate_response(self, user_message: str, context: Optional[str] = None) -> Dict:
        """Generate a response from this agent."""
        if not self.config.is_active:
            raise ValueError(f"Agent {self.config.role} is not active")
        
        # Prepare the full prompt with context if provided
        full_message = user_message
        if context:
            full_message = f"Context: {context}\n\nUser Message: {user_message}"
        
        result = await llm_service.generate_response(
            model_id=self.config.model_id,
            system_prompt=self.config.system_prompt,
            user_message=full_message,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens
        )
        
        # Add agent metadata to result
        result.update({
            "agent_role": self.config.role,
            "agent_id": self.agent_id
        })
        
        return result
    
    async def critique_response(self, original_message: str, response_to_critique: str) -> Dict:
        """Generate a critique of another agent's response."""
        if self.config.role != "critic":
            raise ValueError("Only critic agents can critique responses")
        
        critique_message = f"""Original Query: {original_message}

Response to Evaluate: {response_to_critique}

Please evaluate this response according to your role as a critic."""
        
        return await self.generate_response(critique_message)
    
    async def refine_response(self, original_message: str, initial_response: str, critique: str) -> Dict:
        """Refine a response based on critique feedback."""
        if self.config.role != "refiner":
            raise ValueError("Only refiner agents can refine responses")
        
        refine_message = f"""Original Query: {original_message}

Initial Response: {initial_response}

Critique Feedback: {critique}

Please create an improved version of the initial response that addresses the critique feedback."""
        
        return await self.generate_response(refine_message)
    
    async def synthesize_responses(self, original_message: str, responses: List[Dict]) -> Dict:
        """Synthesize multiple responses into a final response."""
        if self.config.role != "synthesizer":
            raise ValueError("Only synthesizer agents can synthesize responses")
        
        response_text = f"Original Query: {original_message}\n\n"
        response_text += "Multiple Agent Responses:\n"
        
        for i, resp in enumerate(responses, 1):
            response_text += f"\nResponse {i} (from {resp.get('agent_role', 'unknown')}):\n"
            response_text += resp.get('response', '')
            response_text += "\n"
        
        response_text += "\nPlease synthesize these responses into a single, comprehensive final response."
        
        return await self.generate_response(response_text)


class AgentTeam:
    """Collection of agents working together."""
    
    def __init__(self, agents: List[Agent]):
        self.agents = {agent.config.role: agent for agent in agents}
        self.active_agents = {role: agent for role, agent in self.agents.items() if agent.config.is_active}
    
    def get_agent(self, role: str) -> Optional[Agent]:
        """Get an agent by role."""
        return self.active_agents.get(role)
    
    def get_all_agents(self) -> List[Agent]:
        """Get all active agents."""
        return list(self.active_agents.values())
    
    def has_role(self, role: str) -> bool:
        """Check if team has an active agent with the specified role."""
        return role in self.active_agents
    
    def get_roles(self) -> List[str]:
        """Get all available active roles."""
        return list(self.active_agents.keys())


# Global agent factory instance
agent_factory = AgentFactory()