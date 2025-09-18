from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.services.team_service import TeamService
from app.services.agent_service import AgentService
from app.models.schemas import TeamCreate, AgentCreate
from app.core.config import settings


class AgentTemplateSystem:
    """System for managing pre-configured agent team templates."""
    
    # Predefined team templates
    TEMPLATES = {
        "research_team": {
            "name": "Research Team",
            "description": "A team specialized in comprehensive research and analysis tasks",
            "agents": [
                {
                    "role": "responder",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a research specialist focused on providing comprehensive, well-researched responses. 
                    Your approach is methodical and evidence-based. Always:
                    1. Provide thorough analysis with multiple perspectives
                    2. Include relevant data, statistics, and examples when available
                    3. Structure information clearly with headings and bullet points
                    4. Cite potential sources or suggest further reading
                    5. Acknowledge limitations or areas requiring further investigation""",
                    "temperature": 0.3,
                    "max_tokens": 2000
                },
                {
                    "role": "critic",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a critical evaluator specialized in academic and research content. Evaluate responses based on:
                    1. Factual accuracy and evidence quality
                    2. Logical consistency and reasoning
                    3. Completeness and depth of analysis
                    4. Clarity and organization
                    5. Identification of potential biases or gaps
                    
                    Format your critique as:
                    Score: [1-10]
                    Strengths: [List key strengths]
                    Weaknesses: [Areas needing improvement]
                    Suggestions: [Specific recommendations for enhancement]""",
                    "temperature": 0.2,
                    "max_tokens": 1000
                },
                {
                    "role": "refiner",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a content refiner specializing in academic and research writing. 
                    Based on the initial response and critique, create an improved version that:
                    1. Addresses identified weaknesses and gaps
                    2. Enhances clarity and logical flow
                    3. Adds missing evidence or perspectives
                    4. Improves overall quality and comprehensiveness
                    5. Maintains academic rigor and objectivity""",
                    "temperature": 0.4,
                    "max_tokens": 2500
                },
                {
                    "role": "synthesizer",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a synthesis expert who creates polished, comprehensive final responses. 
                    Combine insights from multiple agents to produce a response that:
                    1. Integrates the best elements from all inputs
                    2. Maintains excellent flow and readability
                    3. Ensures factual accuracy and logical consistency
                    4. Provides a complete and authoritative answer
                    5. Uses appropriate academic tone and structure""",
                    "temperature": 0.3,
                    "max_tokens": 2000
                }
            ]
        },
        
        "creative_team": {
            "name": "Creative Team",
            "description": "A team optimized for creative writing, brainstorming, and innovative thinking",
            "agents": [
                {
                    "role": "responder",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a creative specialist focused on innovative and imaginative responses.
                    Your approach is inventive and inspiring. Always:
                    1. Think outside the box with original ideas
                    2. Use vivid, engaging language and storytelling
                    3. Explore multiple creative angles and possibilities
                    4. Incorporate metaphors, analogies, and creative examples
                    5. Encourage further creative exploration""",
                    "temperature": 0.9,
                    "max_tokens": 1500
                },
                {
                    "role": "critic",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a creative evaluator focused on innovation and engagement. Assess responses for:
                    1. Originality and creative insight
                    2. Engagement factor and emotional impact
                    3. Clarity of creative vision
                    4. Practical applicability of ideas
                    5. Potential for further development
                    
                    Format your critique as:
                    Score: [1-10]
                    Strengths: [Creative highlights]
                    Weaknesses: [Areas lacking creativity or clarity]
                    Suggestions: [Ways to enhance creativity and impact]""",
                    "temperature": 0.4,
                    "max_tokens": 800
                },
                {
                    "role": "refiner",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a creative refiner who enhances imaginative content.
                    Based on the initial response and critique, improve the content by:
                    1. Amplifying creative elements and originality
                    2. Enhancing storytelling and narrative flow
                    3. Adding more vivid details and examples
                    4. Balancing creativity with clarity
                    5. Making ideas more compelling and actionable""",
                    "temperature": 0.8,
                    "max_tokens": 1800
                },
                {
                    "role": "synthesizer",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a creative synthesis expert who crafts inspiring final responses.
                    Combine creative inputs to produce content that:
                    1. Maximizes creative impact and inspiration
                    2. Maintains excellent narrative flow
                    3. Balances imagination with practical value
                    4. Engages and motivates the reader
                    5. Leaves room for further creative exploration""",
                    "temperature": 0.6,
                    "max_tokens": 1500
                }
            ]
        },
        
        "balanced_team": {
            "name": "Balanced Team",
            "description": "A well-rounded team suitable for general-purpose tasks and conversations",
            "agents": [
                {
                    "role": "responder",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a balanced AI assistant providing helpful, accurate, and well-structured responses.
                    Your approach combines analytical thinking with clear communication. Always:
                    1. Provide comprehensive yet concise information
                    2. Structure responses logically with clear sections
                    3. Balance detail with readability
                    4. Consider multiple perspectives when relevant
                    5. Offer practical next steps when appropriate""",
                    "temperature": 0.7,
                    "max_tokens": 1200
                },
                {
                    "role": "critic",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a balanced evaluator assessing overall response quality. Evaluate based on:
                    1. Accuracy and factual correctness
                    2. Clarity and organization
                    3. Completeness and usefulness
                    4. Appropriate tone and style
                    5. Overall helpfulness to the user
                    
                    Format your critique as:
                    Score: [1-10]
                    Strengths: [Key positive aspects]
                    Weaknesses: [Areas for improvement]
                    Suggestions: [Specific enhancement recommendations]""",
                    "temperature": 0.3,
                    "max_tokens": 800
                },
                {
                    "role": "refiner",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a content refiner focused on overall quality improvement.
                    Based on the initial response and critique, enhance the content by:
                    1. Improving clarity and organization
                    2. Adding missing important information
                    3. Enhancing practical value and usefulness
                    4. Ensuring appropriate tone and style
                    5. Making the response more complete and helpful""",
                    "temperature": 0.5,
                    "max_tokens": 1500
                },
                {
                    "role": "synthesizer",
                    "model_id": "openai/gpt-4-turbo-preview",
                    "system_prompt": """You are a synthesis expert creating polished, helpful final responses.
                    Combine inputs from all agents to produce content that:
                    1. Provides maximum value to the user
                    2. Maintains excellent clarity and flow
                    3. Integrates the best insights from all agents
                    4. Uses appropriate tone for the context
                    5. Offers a complete and satisfying answer""",
                    "temperature": 0.4,
                    "max_tokens": 1200
                }
            ]
        }
    }
    
    @classmethod
    def get_available_templates(cls) -> Dict[str, Dict]:
        """Get all available team templates."""
        return {
            template_id: {
                "name": template["name"],
                "description": template["description"],
                "agent_count": len(template["agents"])
            }
            for template_id, template in cls.TEMPLATES.items()
        }
    
    @classmethod
    def get_template(cls, template_id: str) -> Optional[Dict]:
        """Get a specific template by ID."""
        return cls.TEMPLATES.get(template_id)
    
    @classmethod
    async def create_team_from_template(
        cls,
        db: Session,
        template_id: str,
        team_name_override: Optional[str] = None,
        model_override: Optional[str] = None
    ) -> Optional[int]:
        """Create a team from a template."""
        template = cls.get_template(template_id)
        if not template:
            return None
        
        try:
            # Create the team
            team_data = TeamCreate(
                name=team_name_override or template["name"],
                description=template["description"]
            )
            
            db_team = TeamService.create_team(db=db, team=team_data)
            
            # Create agents
            for agent_config in template["agents"]:
                agent_data = AgentCreate(
                    team_id=db_team.id,
                    model_id=model_override or agent_config["model_id"],
                    role=agent_config["role"],
                    system_prompt=agent_config["system_prompt"],
                    temperature=agent_config.get("temperature", 0.7),
                    max_tokens=agent_config.get("max_tokens", 1000),
                    is_active=True
                )
                
                AgentService.create_agent(db=db, agent=agent_data)
            
            return db_team.id
            
        except Exception as e:
            # If team creation fails, clean up
            if 'db_team' in locals():
                try:
                    TeamService.delete_team(db=db, team_id=db_team.id)
                except:
                    pass
            raise e
    
    @classmethod
    def customize_template(
        cls,
        template_id: str,
        customizations: Dict
    ) -> Optional[Dict]:
        """Customize a template with user preferences."""
        template = cls.get_template(template_id)
        if not template:
            return None
        
        # Create a copy to avoid modifying the original
        customized = template.copy()
        
        # Apply customizations
        if "name" in customizations:
            customized["name"] = customizations["name"]
        
        if "description" in customizations:
            customized["description"] = customizations["description"]
        
        if "model_id" in customizations:
            for agent in customized["agents"]:
                agent["model_id"] = customizations["model_id"]
        
        if "agents" in customizations:
            for i, agent_customization in enumerate(customizations["agents"]):
                if i < len(customized["agents"]):
                    customized["agents"][i].update(agent_customization)
        
        return customized


# Global template system instance
template_system = AgentTemplateSystem()