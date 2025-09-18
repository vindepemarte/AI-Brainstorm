'use client';

import { useState } from 'react';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { toast } from 'react-hot-toast';
import ModelSelector from '../ui/ModelSelector';

interface Agent {
  id: number;
  model_id: string;
  role: string;
  system_prompt: string;
  temperature: number;
  max_tokens: number;
  is_active: boolean;
}

interface Team {
  id: number;
  name: string;
}

interface AgentConfigurationProps {
  team: Team;
  agent?: Agent | null;
  onSave: () => void;
  onClose: () => void;
}

const AGENT_ROLES = [
  { value: 'responder', label: 'Responder', description: 'Generates initial responses to user queries' },
  { value: 'critic', label: 'Critic', description: 'Evaluates and critiques responses for quality' },
  { value: 'refiner', label: 'Refiner', description: 'Improves responses based on critique feedback' },
  { value: 'synthesizer', label: 'Synthesizer', description: 'Combines multiple responses into a final answer' },
];

const DEFAULT_PROMPTS = {
  responder: `You are a helpful AI assistant responding to user queries. 
Provide comprehensive, accurate, and well-structured responses. 
Focus on being informative while maintaining clarity and readability.`,

  critic: `You are a critical evaluator of AI responses. Your role is to:
1. Analyze the quality, accuracy, and completeness of responses
2. Identify potential issues, biases, or missing information
3. Rate the response on a scale of 1-10 based on helpfulness and accuracy
4. Provide specific feedback for improvement

Format your critique as:
Score: [1-10]
Strengths: [List key strengths]
Weaknesses: [List areas for improvement]
Suggestions: [Specific improvement recommendations]`,

  refiner: `You are a response refiner. Your role is to:
1. Take an initial response and critique feedback
2. Create an improved version that addresses the identified issues
3. Enhance clarity, accuracy, and completeness
4. Maintain the original intent while improving quality

Focus on making the response more helpful, accurate, and comprehensive.`,

  synthesizer: `You are a synthesis agent. Your role is to:
1. Review multiple responses and critiques from other agents
2. Combine the best elements from different responses
3. Create a final, polished response that incorporates improvements
4. Ensure the final output is coherent, comprehensive, and of high quality

Create a unified response that leverages the strengths of all inputs.`,
};

const AgentConfiguration = ({ team, agent, onSave, onClose }: AgentConfigurationProps) => {
  const [formData, setFormData] = useState({
    model_id: agent?.model_id || 'openai/gpt-3.5-turbo',
    role: agent?.role || 'responder',
    system_prompt: agent?.system_prompt || DEFAULT_PROMPTS.responder,
    temperature: agent?.temperature || 0.7,
    max_tokens: agent?.max_tokens || 1000,
    is_active: agent?.is_active ?? true,
  });

  const [isLoading, setIsLoading] = useState(false);

  const handleRoleChange = (role: string) => {
    setFormData(prev => ({
      ...prev,
      role,
      system_prompt: DEFAULT_PROMPTS[role as keyof typeof DEFAULT_PROMPTS] || prev.system_prompt,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const url = agent 
        ? `http://localhost:8000/api/v1/agents/${agent.id}`
        : 'http://localhost:8000/api/v1/agents/';
      
      const method = agent ? 'PUT' : 'POST';
      
      const payload = agent 
        ? formData 
        : { ...formData, team_id: team.id };

      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });

      if (response.ok) {
        toast.success(agent ? 'Agent updated successfully' : 'Agent created successfully');
        onSave();
      } else {
        const error = await response.json();
        toast.error(error.detail || 'Failed to save agent');
      }
    } catch (error) {
      console.error('Failed to save agent:', error);
      toast.error('Failed to save agent');
    } finally {
      setIsLoading(false);
    }
  };

  const deleteAgent = async () => {
    if (!agent || !confirm('Are you sure you want to delete this agent?')) {
      return;
    }

    setIsLoading(true);

    try {
      const response = await fetch(`http://localhost:8000/api/v1/agents/${agent.id}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        toast.success('Agent deleted successfully');
        onSave();
      } else {
        toast.error('Failed to delete agent');
      }
    } catch (error) {
      console.error('Failed to delete agent:', error);
      toast.error('Failed to delete agent');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-20 mx-auto p-5 border w-11/12 max-w-2xl shadow-lg rounded-md bg-white">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-gray-900">
            {agent ? 'Edit Agent' : 'Create New Agent'}
          </h3>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-600"
          >
            <XMarkIcon className="h-6 w-6" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Role Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Agent Role
            </label>
            <div className="space-y-2">
              {AGENT_ROLES.map((role) => (
                <label key={role.value} className="flex items-start">
                  <input
                    type="radio"
                    name="role"
                    value={role.value}
                    checked={formData.role === role.value}
                    onChange={(e) => handleRoleChange(e.target.value)}
                    className="mt-1 h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300"
                  />
                  <div className="ml-3">
                    <div className="text-sm font-medium text-gray-900">{role.label}</div>
                    <div className="text-sm text-gray-600">{role.description}</div>
                  </div>
                </label>
              ))}
            </div>
          </div>

          {/* Model Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Model
            </label>
            <ModelSelector 
              selectedModel={formData.model_id}
              onModelChange={(modelId) => setFormData(prev => ({ ...prev, model_id: modelId }))}
              className="w-full"
              showPopularFirst={false}
            />
          </div>

          {/* System Prompt */}
          <div>
            <label htmlFor="system_prompt" className="block text-sm font-medium text-gray-700">
              System Prompt
            </label>
            <textarea
              id="system_prompt"
              value={formData.system_prompt}
              onChange={(e) => setFormData(prev => ({ ...prev, system_prompt: e.target.value }))}
              rows={6}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              placeholder="Enter the system prompt for this agent..."
            />
          </div>

          {/* Temperature */}
          <div>
            <label htmlFor="temperature" className="block text-sm font-medium text-gray-700">
              Temperature: {formData.temperature}
            </label>
            <input
              type="range"
              id="temperature"
              min="0"
              max="2"
              step="0.1"
              value={formData.temperature}
              onChange={(e) => setFormData(prev => ({ ...prev, temperature: parseFloat(e.target.value) }))}
              className="mt-1 block w-full"
            />
            <div className="flex justify-between text-xs text-gray-600">
              <span>Conservative</span>
              <span>Creative</span>
            </div>
          </div>

          {/* Max Tokens */}
          <div>
            <label htmlFor="max_tokens" className="block text-sm font-medium text-gray-700">
              Max Tokens
            </label>
            <input
              type="number"
              id="max_tokens"
              min="100"
              max="8000"
              step="100"
              value={formData.max_tokens}
              onChange={(e) => setFormData(prev => ({ ...prev, max_tokens: parseInt(e.target.value) }))}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          {/* Active Status */}
          <div className="flex items-center">
            <input
              type="checkbox"
              id="is_active"
              checked={formData.is_active}
              onChange={(e) => setFormData(prev => ({ ...prev, is_active: e.target.checked }))}
              className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            />
            <label htmlFor="is_active" className="ml-2 block text-sm text-gray-900">
              Active
            </label>
          </div>

          {/* Actions */}
          <div className="flex items-center justify-between pt-4">
            <div>
              {agent && (
                <button
                  type="button"
                  onClick={deleteAgent}
                  disabled={isLoading}
                  className="px-4 py-2 border border-transparent text-sm font-medium rounded-md text-red-700 bg-red-100 hover:bg-red-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 disabled:opacity-50"
                >
                  Delete Agent
                </button>
              )}
            </div>
            <div className="flex space-x-3">
              <button
                type="button"
                onClick={onClose}
                disabled={isLoading}
                className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={isLoading}
                className="px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50"
              >
                {isLoading ? 'Saving...' : agent ? 'Update Agent' : 'Create Agent'}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};

export default AgentConfiguration;