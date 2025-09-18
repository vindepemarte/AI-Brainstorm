from typing import Dict, Any, Optional
from langchain_community.chat_models import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from langchain_core.outputs import LLMResult
import httpx
import json
import asyncio
from app.core.config import settings


class OpenRouterLLM:
    """Custom LLM wrapper for OpenRouter API integration."""
    
    def __init__(self, model_id: str, temperature: float = 0.7, max_tokens: int = 1000):
        self.model_id = model_id
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.api_key = settings.OPENROUTER_API_KEY
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        
    async def ainvoke(self, messages: list, **kwargs) -> str:
        """Async invoke method for OpenRouter API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://localhost:3000",
            "X-Title": "AI Collaboration Platform"
        }
        
        # Convert LangChain messages to OpenRouter format
        formatted_messages = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                formatted_messages.append({"role": "user", "content": msg.content})
            elif isinstance(msg, SystemMessage):
                formatted_messages.append({"role": "system", "content": msg.content})
            else:
                formatted_messages.append({"role": "assistant", "content": msg.content})
        
        payload = {
            "model": self.model_id,
            "messages": formatted_messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            **kwargs
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=60.0
            )
            
            if response.status_code != 200:
                raise Exception(f"OpenRouter API error: {response.status_code} - {response.text}")
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
    
    def get_num_tokens(self, text: str) -> int:
        """Estimate token count for text."""
        # Simple estimation: ~4 characters per token
        return len(text) // 4
    
    def calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate cost based on token usage."""
        # This would need to be updated with actual OpenRouter pricing
        # For now, using rough estimates
        cost_per_input_token = 0.00003  # $0.03 per 1K tokens
        cost_per_output_token = 0.00006  # $0.06 per 1K tokens
        
        input_cost = (input_tokens / 1000) * cost_per_input_token
        output_cost = (output_tokens / 1000) * cost_per_output_token
        
        return input_cost + output_cost


class LLMService:
    """Service for managing LLM operations."""
    
    def __init__(self):
        self.models = {}
    
    def get_llm(self, model_id: str, temperature: float = 0.7, max_tokens: int = 1000) -> OpenRouterLLM:
        """Get or create an LLM instance."""
        key = f"{model_id}_{temperature}_{max_tokens}"
        if key not in self.models:
            self.models[key] = OpenRouterLLM(
                model_id=model_id,
                temperature=temperature,
                max_tokens=max_tokens
            )
        return self.models[key]
    
    async def generate_response(
        self, 
        model_id: str, 
        system_prompt: str, 
        user_message: str,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Dict[str, Any]:
        """Generate a response from an LLM."""
        llm = self.get_llm(model_id, temperature, max_tokens)
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message)
        ]
        
        try:
            response = await llm.ainvoke(messages)
            
            # Calculate token usage and cost
            input_tokens = llm.get_num_tokens(system_prompt + user_message)
            output_tokens = llm.get_num_tokens(response)
            cost = llm.calculate_cost(input_tokens, output_tokens)
            
            return {
                "response": response,
                "model_id": model_id,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": input_tokens + output_tokens,
                "cost": cost
            }
        except Exception as e:
            raise Exception(f"LLM generation failed: {str(e)}")
    
    async def generate_batch_responses(
        self,
        requests: list[Dict[str, Any]]
    ) -> list[Dict[str, Any]]:
        """Generate multiple responses concurrently."""
        tasks = []
        for req in requests:
            task = self.generate_response(
                model_id=req["model_id"],
                system_prompt=req["system_prompt"],
                user_message=req["user_message"],
                temperature=req.get("temperature", 0.7),
                max_tokens=req.get("max_tokens", 1000)
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results


# Global LLM service instance
llm_service = LLMService()