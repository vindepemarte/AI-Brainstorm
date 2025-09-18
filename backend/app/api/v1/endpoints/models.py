from fastapi import APIRouter, HTTPException, status
from typing import List, Dict, Any, Optional
import httpx
from app.core.config import settings

router = APIRouter()


@router.get("/", response_model=List[Dict[str, Any]])
async def list_models():
    """List all available models from OpenRouter."""
    try:
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://openrouter.ai/api/v1/models",
                headers=headers,
                timeout=30.0
            )
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"OpenRouter API error: {response.status_code} - {response.text}"
                )
            
            models_data = response.json()
            
            # Filter and format models for easier use
            formatted_models = []
            for model in models_data.get("data", []):
                formatted_models.append({
                    "id": model.get("id"),
                    "name": model.get("name", model.get("id")),
                    "description": model.get("description", ""),
                    "context_length": model.get("context_length", 0),
                    "pricing": {
                        "prompt": model.get("pricing", {}).get("prompt", "0"),
                        "completion": model.get("pricing", {}).get("completion", "0")
                    },
                    "top_provider": model.get("top_provider", {}),
                    "per_request_limits": model.get("per_request_limits")
                })
            
            return formatted_models
            
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to connect to OpenRouter: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list models: {str(e)}"
        )


@router.get("/popular")
async def list_popular_models():
    """List popular/recommended models for the application."""
    try:
        all_models = await list_models()
        
        # Define popular model IDs that work well for our use case
        popular_model_ids = [
            "anthropic/claude-3.5-sonnet",
            "anthropic/claude-3-haiku",
            "openai/gpt-4o",
            "openai/gpt-4o-mini",
            "openai/gpt-3.5-turbo",
            "meta-llama/llama-3.1-8b-instruct",
            "meta-llama/llama-3.1-70b-instruct",
            "google/gemini-pro",
            "google/gemini-flash-1.5",
            "mistralai/mistral-7b-instruct",
            "mistralai/mixtral-8x7b-instruct",
        ]
        
        popular_models = []
        for model in all_models:
            if model["id"] in popular_model_ids:
                popular_models.append(model)
        
        # Add any missing popular models that might not be in the exact list
        found_ids = {model["id"] for model in popular_models}
        for model in all_models:
            if len(popular_models) >= 20:  # Limit to 20 popular models
                break
            if model["id"] not in found_ids:
                model_id = model["id"].lower()
                if any(provider in model_id for provider in ["openai", "anthropic", "google", "meta-llama", "mistral"]):
                    popular_models.append(model)
        
        return popular_models
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list popular models: {str(e)}"
        )


@router.get("/default")
async def get_default_model():
    """Get the current default model configuration."""
    return {
        "model_id": settings.DEFAULT_MODEL,
        "max_tokens": settings.MAX_TOKENS,
        "temperature": 0.7
    }


@router.post("/test")
async def test_model(model_request: dict):
    """Test if a model is working correctly."""
    try:
        model_id = model_request.get("model_id")
        if not model_id:
            raise ValueError("model_id is required")
            
        from app.services.llm_service import llm_service
        
        result = await llm_service.generate_response(
            model_id=model_id,
            system_prompt="You are a helpful assistant.",
            user_message="Hello! Please respond with 'Model test successful' if you can understand this message.",
            temperature=0.7,
            max_tokens=50
        )
        
        return {
            "success": True,
            "model_id": model_id,
            "response": result["response"],
            "tokens_used": result["total_tokens"],
            "cost": result["cost"]
        }
        
    except Exception as e:
        return {
            "success": False,
            "model_id": model_request.get("model_id", "unknown"),
            "error": str(e)
        }