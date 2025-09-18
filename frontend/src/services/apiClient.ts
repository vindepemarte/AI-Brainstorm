// API Client Service for AI Collaboration Platform

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

// Types
export interface Team {
  id: number;
  name: string;
  description?: string;
  created_at: string;
  updated_at: string;
  agents?: Agent[];
}

export interface Agent {
  id: number;
  team_id: number;
  model_id: string;
  role: string;
  system_prompt: string;
  temperature: number;
  max_tokens: number;
  is_active: boolean;
  created_at: string;
}

export interface Conversation {
  id: number;
  title: string;
  team_id?: number;
  created_at: string;
  updated_at: string;
  messages?: Message[];
}

export interface Message {
  id: number;
  conversation_id: number;
  agent_id?: number;
  role: 'user' | 'assistant' | 'system';
  content: string;
  token_count?: number;
  cost?: number;
  langsmith_trace_id?: string;
  metadata?: string;
  created_at: string;
}

export interface CollaborationRequest {
  conversation_id: number;
  message: string;
  team_id?: number;
  max_iterations?: number;
}

export interface CollaborationResponse {
  message_id: number;
  final_response: string;
  agent_responses: AgentResponse[];
  trace_id?: string;
  trace_url?: string;
  iterations_performed: number;
  total_tokens: number;
  total_cost: number;
}

export interface AgentResponse {
  agent_role: string;
  content: string;
  token_count: number;
  cost: number;
  model_id: string;
}

// Error handling
class ApiError extends Error {
  constructor(public status: number, message: string, public details?: any) {
    super(message);
    this.name = 'ApiError';
  }
}

// Base API client class
class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    
    const defaultOptions: RequestInit = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    };

    const config = { ...defaultOptions, ...options };

    try {
      const response = await fetch(url, config);
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new ApiError(
          response.status,
          errorData.detail || `HTTP ${response.status}: ${response.statusText}`,
          errorData
        );
      }

      // Handle 204 No Content responses
      if (response.status === 204) {
        return {} as T;
      }

      return await response.json();
    } catch (error) {
      if (error instanceof ApiError) {
        throw error;
      }
      throw new ApiError(0, `Network error: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  // Teams API
  async getTeams(): Promise<Team[]> {
    return this.request<Team[]>('/teams/');
  }

  async getTeam(id: number): Promise<Team> {
    return this.request<Team>(`/teams/${id}`);
  }

  async createTeam(team: Omit<Team, 'id' | 'created_at' | 'updated_at'>): Promise<Team> {
    return this.request<Team>('/teams/', {
      method: 'POST',
      body: JSON.stringify(team),
    });
  }

  async updateTeam(id: number, team: Partial<Omit<Team, 'id' | 'created_at' | 'updated_at'>>): Promise<Team> {
    return this.request<Team>(`/teams/${id}`, {
      method: 'PUT',
      body: JSON.stringify(team),
    });
  }

  async deleteTeam(id: number): Promise<void> {
    return this.request<void>(`/teams/${id}`, {
      method: 'DELETE',
    });
  }

  // Agents API
  async getAgents(teamId?: number): Promise<Agent[]> {
    const params = teamId ? `?team_id=${teamId}` : '';
    return this.request<Agent[]>(`/agents/${params}`);
  }

  async getAgent(id: number): Promise<Agent> {
    return this.request<Agent>(`/agents/${id}`);
  }

  async createAgent(agent: Omit<Agent, 'id' | 'created_at'>): Promise<Agent> {
    return this.request<Agent>('/agents/', {
      method: 'POST',
      body: JSON.stringify(agent),
    });
  }

  async updateAgent(id: number, agent: Partial<Omit<Agent, 'id' | 'created_at'>>): Promise<Agent> {
    return this.request<Agent>(`/agents/${id}`, {
      method: 'PUT',
      body: JSON.stringify(agent),
    });
  }

  async deleteAgent(id: number): Promise<void> {
    return this.request<void>(`/agents/${id}`, {
      method: 'DELETE',
    });
  }

  async deactivateAgent(id: number): Promise<Agent> {
    return this.request<Agent>(`/agents/${id}/deactivate`, {
      method: 'PATCH',
    });
  }

  // Conversations API
  async getConversations(teamId?: number): Promise<Conversation[]> {
    const params = teamId ? `?team_id=${teamId}` : '';
    return this.request<Conversation[]>(`/conversations/${params}`);
  }

  async getConversation(id: number): Promise<Conversation> {
    return this.request<Conversation>(`/conversations/${id}`);
  }

  async createConversation(conversation: Omit<Conversation, 'id' | 'created_at' | 'updated_at'>): Promise<Conversation> {
    return this.request<Conversation>('/conversations/', {
      method: 'POST',
      body: JSON.stringify(conversation),
    });
  }

  async updateConversation(id: number, conversation: Partial<Omit<Conversation, 'id' | 'created_at' | 'updated_at'>>): Promise<Conversation> {
    return this.request<Conversation>(`/conversations/${id}`, {
      method: 'PUT',
      body: JSON.stringify(conversation),
    });
  }

  async deleteConversation(id: number): Promise<void> {
    return this.request<void>(`/conversations/${id}`, {
      method: 'DELETE',
    });
  }

  async searchConversations(query: string, skip: number = 0, limit: number = 100): Promise<Conversation[]> {
    return this.request<Conversation[]>(`/conversations/search/?query=${encodeURIComponent(query)}&skip=${skip}&limit=${limit}`);
  }

  async getConversationStats(id: number): Promise<{total_messages: number, total_tokens: number, total_cost: number}> {
    return this.request(`/conversations/${id}/stats`);
  }

  // Messages API
  async getMessages(conversationId?: number, skip: number = 0, limit: number = 100): Promise<Message[]> {
    const params = conversationId ? `?conversation_id=${conversationId}&skip=${skip}&limit=${limit}` : `?skip=${skip}&limit=${limit}`;
    return this.request<Message[]>(`/messages/${params}`);
  }

  async getMessage(id: number): Promise<Message> {
    return this.request<Message>(`/messages/${id}`);
  }

  async createMessage(message: Omit<Message, 'id' | 'created_at'>): Promise<Message> {
    return this.request<Message>('/messages/', {
      method: 'POST',
      body: JSON.stringify(message),
    });
  }

  async updateMessage(id: number, message: Partial<Omit<Message, 'id' | 'created_at'>>): Promise<Message> {
    return this.request<Message>(`/messages/${id}`, {
      method: 'PUT',
      body: JSON.stringify(message),
    });
  }

  async deleteMessage(id: number): Promise<void> {
    return this.request<void>(`/messages/${id}`, {
      method: 'DELETE',
    });
  }

  async updateMessageStats(id: number, tokenCount: number, cost: number, traceId?: string): Promise<Message> {
    const params = new URLSearchParams({
      token_count: tokenCount.toString(),
      cost: cost.toString(),
    });
    if (traceId) {
      params.append('trace_id', traceId);
    }
    
    return this.request<Message>(`/messages/${id}/stats?${params.toString()}`, {
      method: 'PATCH',
    });
  }

  // Collaboration API
  async collaborate(request: CollaborationRequest): Promise<CollaborationResponse> {
    return this.request<CollaborationResponse>('/collaborate/', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  }

  async quickCollaborate(conversationId: number, message: string, modelId?: string): Promise<CollaborationResponse> {
    const params = new URLSearchParams({
      conversation_id: conversationId.toString(),
      message: message,
    });
    if (modelId) {
      params.append('model_id', modelId);
    }

    return this.request<CollaborationResponse>(`/collaborate/quick?${params.toString()}`, {
      method: 'POST',
    });
  }

  // WebSocket status
  async getCollaborationStatus(conversationId: number): Promise<{conversation_id: number, active_connections: number, status: string}> {
    return this.request(`/ws/collaborate/${conversationId}/status`);
  }
}

// Create and export a singleton instance
export const apiClient = new ApiClient();

// Export the class for testing or custom instances
export { ApiClient };

// Utility functions
export const handleApiError = (error: unknown): string => {
  if (error instanceof ApiError) {
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return 'An unknown error occurred';
};

export const isApiError = (error: unknown): error is ApiError => {
  return error instanceof ApiError;
};