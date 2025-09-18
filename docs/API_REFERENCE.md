# API Reference

The AI Collaboration Platform provides a comprehensive REST API for managing teams, agents, conversations, and multi-agent collaborations.

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Currently, the API does not require authentication for local development. For production deployments, implement proper authentication mechanisms.

## Endpoints Overview

### Teams Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/teams/` | List all teams |
| POST | `/teams/` | Create a new team |
| GET | `/teams/{id}` | Get team details with agents |
| PUT | `/teams/{id}` | Update team |
| DELETE | `/teams/{id}` | Delete team |
| GET | `/teams/name/{name}` | Get team by name |

### Agents Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/agents/` | List all agents |
| POST | `/agents/` | Create a new agent |
| GET | `/agents/{id}` | Get agent details |
| PUT | `/agents/{id}` | Update agent |
| DELETE | `/agents/{id}` | Delete agent |
| PATCH | `/agents/{id}/deactivate` | Deactivate agent |

### Conversations Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/conversations/` | List conversations |
| POST | `/conversations/` | Create conversation |
| GET | `/conversations/{id}` | Get conversation with messages |
| PUT | `/conversations/{id}` | Update conversation |
| DELETE | `/conversations/{id}` | Delete conversation |
| GET | `/conversations/search/` | Search conversations |
| GET | `/conversations/{id}/stats` | Get conversation statistics |

### Messages Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/messages/` | List messages |
| POST | `/messages/` | Create message |
| GET | `/messages/{id}` | Get message |
| PUT | `/messages/{id}` | Update message |
| DELETE | `/messages/{id}` | Delete message |
| PATCH | `/messages/{id}/stats` | Update message statistics |

### Collaboration

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/collaborate/` | Execute multi-agent collaboration |
| POST | `/collaborate/quick` | Quick single-agent response |

## Detailed API Documentation

### Teams

#### Create Team

```http
POST /api/v1/teams/
Content-Type: application/json

{
  "name": "Research Team",
  "description": "A team specialized in research tasks"
}
```

**Response:**
```json
{
  "id": 1,
  "name": "Research Team",
  "description": "A team specialized in research tasks",
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### Get Team with Agents

```http
GET /api/v1/teams/1
```

**Response:**
```json
{
  "id": 1,
  "name": "Research Team",
  "description": "A team specialized in research tasks",
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z",
  "agents": [
    {
      "id": 1,
      "team_id": 1,
      "model_id": "openai/gpt-4-turbo-preview",
      "role": "responder",
      "system_prompt": "You are a helpful AI assistant...",
      "temperature": 0.7,
      "max_tokens": 1000,
      "is_active": true,
      "created_at": "2024-01-01T12:00:00Z"
    }
  ]
}
```

### Agents

#### Create Agent

```http
POST /api/v1/agents/
Content-Type: application/json

{
  "team_id": 1,
  "model_id": "openai/gpt-4-turbo-preview",
  "role": "responder",
  "system_prompt": "You are a helpful AI assistant responding to user queries.",
  "temperature": 0.7,
  "max_tokens": 1000,
  "is_active": true
}
```

**Response:**
```json
{
  "id": 1,
  "team_id": 1,
  "model_id": "openai/gpt-4-turbo-preview",
  "role": "responder",
  "system_prompt": "You are a helpful AI assistant responding to user queries.",
  "temperature": 0.7,
  "max_tokens": 1000,
  "is_active": true,
  "created_at": "2024-01-01T12:00:00Z"
}
```

### Conversations

#### Create Conversation

```http
POST /api/v1/conversations/
Content-Type: application/json

{
  "title": "My Research Project",
  "team_id": 1
}
```

**Response:**
```json
{
  "id": 1,
  "title": "My Research Project",
  "team_id": 1,
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

### Collaboration

#### Multi-Agent Collaboration

```http
POST /api/v1/collaborate/
Content-Type: application/json

{
  "conversation_id": 1,
  "message": "What are the latest developments in AI research?",
  "team_id": 1,
  "max_iterations": 3
}
```

**Response:**
```json
{
  "message_id": 123,
  "final_response": "Based on the latest research and analysis...",
  "agent_responses": [
    {
      "agent_role": "responder",
      "content": "Initial response about AI research...",
      "token_count": 150,
      "cost": 0.0045,
      "model_id": "openai/gpt-4-turbo-preview"
    },
    {
      "agent_role": "critic",
      "content": "Score: 8/10...",
      "token_count": 100,
      "cost": 0.003,
      "model_id": "openai/gpt-4-turbo-preview"
    }
  ],
  "trace_id": "abc-123-def",
  "trace_url": "https://smith.langchain.com/projects/ai-collaboration-platform/traces/abc-123-def",
  "iterations_performed": 2,
  "total_tokens": 250,
  "total_cost": 0.0075
}
```

#### Quick Response

```http
POST /api/v1/collaborate/quick
Content-Type: application/json

{
  "conversation_id": 1,
  "message": "Hello, how are you?",
  "model_id": "openai/gpt-3.5-turbo"
}
```

**Response:**
```json
{
  "message_id": 124,
  "final_response": "Hello! I'm doing well, thank you for asking.",
  "agent_responses": [
    {
      "agent_role": "responder",
      "content": "Hello! I'm doing well, thank you for asking.",
      "token_count": 15,
      "cost": 0.0003,
      "model_id": "openai/gpt-3.5-turbo"
    }
  ],
  "trace_id": null,
  "trace_url": null,
  "iterations_performed": 1,
  "total_tokens": 15,
  "total_cost": 0.0003
}
```

## Error Responses

All endpoints return standard HTTP status codes and JSON error responses:

```json
{
  "detail": "Error description"
}
```

Common status codes:
- `200`: Success
- `201`: Created
- `204`: No Content (for deletions)
- `400`: Bad Request
- `404`: Not Found
- `422`: Validation Error
- `500`: Internal Server Error

## Data Models

### Team
```json
{
  "id": "integer",
  "name": "string",
  "description": "string (optional)",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Agent
```json
{
  "id": "integer",
  "team_id": "integer",
  "model_id": "string",
  "role": "string",
  "system_prompt": "string",
  "temperature": "float (0-2)",
  "max_tokens": "integer",
  "is_active": "boolean",
  "created_at": "datetime"
}
```

### Conversation
```json
{
  "id": "integer",
  "title": "string",
  "team_id": "integer (optional)",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Message
```json
{
  "id": "integer",
  "conversation_id": "integer",
  "agent_id": "integer (optional)",
  "role": "string (user|assistant|system)",
  "content": "string",
  "token_count": "integer",
  "cost": "decimal",
  "langsmith_trace_id": "string (optional)",
  "metadata": "string (optional)",
  "created_at": "datetime"
}
```

## Available Models

The platform supports various LLM providers through OpenRouter:

- `openai/gpt-4-turbo-preview`
- `openai/gpt-4`
- `openai/gpt-3.5-turbo`
- `anthropic/claude-3-opus`
- `anthropic/claude-3-sonnet`
- `anthropic/claude-3-haiku`
- `meta-llama/llama-2-70b-chat`
- `google/gemini-pro`

## Agent Roles

The system supports four primary agent roles:

1. **Responder**: Generates initial responses to user queries
2. **Critic**: Evaluates and critiques responses for quality
3. **Refiner**: Improves responses based on critique feedback  
4. **Synthesizer**: Combines multiple responses into a final answer

## Rate Limiting

Currently, no rate limiting is implemented. For production use, implement appropriate rate limiting based on your requirements.

## Interactive Documentation

Visit `http://localhost:8000/docs` for interactive API documentation powered by Swagger UI.