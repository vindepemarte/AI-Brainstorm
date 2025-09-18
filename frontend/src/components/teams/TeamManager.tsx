'use client';

import { useState, useEffect } from 'react';
import { PlusIcon, PencilIcon, TrashIcon } from '@heroicons/react/24/outline';
import { toast } from 'react-hot-toast';
import AgentConfiguration from './AgentConfiguration';

interface Agent {
  id: number;
  model_id: string;
  role: string;
  system_prompt: string;
  temperature: number;
  max_tokens: number;
  is_active: boolean;
  created_at: string;
}

interface Team {
  id: number;
  name: string;
  description?: string;
  created_at: string;
  updated_at: string;
  agents?: Agent[];
}

interface TeamManagerProps {
  teams: Team[];
  onTeamSelect: (team: Team) => void;
  onTeamUpdate: () => void;
  selectedTeam: Team | null;
}

const TeamManager = ({ teams, onTeamSelect, onTeamUpdate, selectedTeam }: TeamManagerProps) => {
  const [isCreating, setIsCreating] = useState(false);
  const [editingTeam, setEditingTeam] = useState<Team | null>(null);
  const [teamDetails, setTeamDetails] = useState<Team | null>(null);
  const [showAgentConfig, setShowAgentConfig] = useState(false);
  const [editingAgent, setEditingAgent] = useState<Agent | null>(null);
  const [newTeamName, setNewTeamName] = useState('');
  const [newTeamDescription, setNewTeamDescription] = useState('');

  useEffect(() => {
    if (selectedTeam) {
      loadTeamDetails(selectedTeam.id);
    }
  }, [selectedTeam]);

  const loadTeamDetails = async (teamId: number) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/teams/${teamId}`);
      if (response.ok) {
        const team = await response.json();
        setTeamDetails(team);
      }
    } catch (error) {
      console.error('Failed to load team details:', error);
      toast.error('Failed to load team details');
    }
  };

  const createTeam = async () => {
    if (!newTeamName.trim()) return;

    try {
      const response = await fetch('http://localhost:8000/api/v1/teams/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: newTeamName.trim(),
          description: newTeamDescription.trim() || null,
        }),
      });

      if (response.ok) {
        const newTeam = await response.json();
        toast.success('Team created successfully');
        setIsCreating(false);
        setNewTeamName('');
        setNewTeamDescription('');
        onTeamUpdate();
        onTeamSelect(newTeam);
      } else {
        const error = await response.json();
        toast.error(error.detail || 'Failed to create team');
      }
    } catch (error) {
      console.error('Failed to create team:', error);
      toast.error('Failed to create team');
    }
  };

  const updateTeam = async (team: Team) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/teams/${team.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: team.name,
          description: team.description,
        }),
      });

      if (response.ok) {
        toast.success('Team updated successfully');
        setEditingTeam(null);
        onTeamUpdate();
        if (selectedTeam?.id === team.id) {
          loadTeamDetails(team.id);
        }
      } else {
        const error = await response.json();
        toast.error(error.detail || 'Failed to update team');
      }
    } catch (error) {
      console.error('Failed to update team:', error);
      toast.error('Failed to update team');
    }
  };

  const deleteTeam = async (teamId: number) => {
    if (!confirm('Are you sure you want to delete this team? This will also delete all associated agents.')) {
      return;
    }

    try {
      const response = await fetch(`http://localhost:8000/api/v1/teams/${teamId}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        toast.success('Team deleted successfully');
        onTeamUpdate();
        if (selectedTeam?.id === teamId) {
          onTeamSelect(null as any);
          setTeamDetails(null);
        }
      } else {
        toast.error('Failed to delete team');
      }
    } catch (error) {
      console.error('Failed to delete team:', error);
      toast.error('Failed to delete team');
    }
  };

  const handleAgentSave = async () => {
    if (selectedTeam) {
      await loadTeamDetails(selectedTeam.id);
    }
    setShowAgentConfig(false);
    setEditingAgent(null);
  };

  return (
    <div className="flex-1 flex">
      {/* Team List */}
      <div className="w-1/3 bg-white border-r border-gray-200">
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-medium text-gray-900">Teams</h2>
            <button
              onClick={() => setIsCreating(true)}
              className="inline-flex items-center px-3 py-1 border border-transparent text-sm font-medium rounded-md text-blue-700 bg-blue-100 hover:bg-blue-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              <PlusIcon className="h-4 w-4 mr-1" />
              New Team
            </button>
          </div>
        </div>

        {/* Create Team Form */}
        {isCreating && (
          <div className="p-4 border-b border-gray-200 bg-gray-50">
            <div className="space-y-3">
              <input
                type="text"
                placeholder="Team name"
                value={newTeamName}
                onChange={(e) => setNewTeamName(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <textarea
                placeholder="Description (optional)"
                value={newTeamDescription}
                onChange={(e) => setNewTeamDescription(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
                rows={2}
              />
              <div className="flex space-x-2">
                <button
                  onClick={createTeam}
                  disabled={!newTeamName.trim()}
                  className="px-3 py-1 bg-blue-600 text-white text-sm rounded-md hover:bg-blue-700 disabled:opacity-50"
                >
                  Create
                </button>
                <button
                  onClick={() => {
                    setIsCreating(false);
                    setNewTeamName('');
                    setNewTeamDescription('');
                  }}
                  className="px-3 py-1 bg-gray-300 text-gray-700 text-sm rounded-md hover:bg-gray-400"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Teams List */}
        <div className="flex-1 overflow-auto">
          {teams.map((team) => (
            <div
              key={team.id}
              className={`p-4 border-b border-gray-100 cursor-pointer hover:bg-gray-50 ${
                selectedTeam?.id === team.id ? 'bg-blue-50 border-l-4 border-l-blue-500' : ''
              }`}
              onClick={() => onTeamSelect(team)}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  {editingTeam?.id === team.id ? (
                    <div className="space-y-2" onClick={(e) => e.stopPropagation()}>
                      <input
                        type="text"
                        value={editingTeam.name}
                        onChange={(e) => setEditingTeam({ ...editingTeam, name: e.target.value })}
                        className="w-full px-2 py-1 border border-gray-300 rounded text-sm"
                      />
                      <textarea
                        value={editingTeam.description || ''}
                        onChange={(e) => setEditingTeam({ ...editingTeam, description: e.target.value })}
                        className="w-full px-2 py-1 border border-gray-300 rounded text-sm resize-none"
                        rows={2}
                      />
                      <div className="flex space-x-2">
                        <button
                          onClick={() => updateTeam(editingTeam)}
                          className="px-2 py-1 bg-blue-600 text-white text-xs rounded"
                        >
                          Save
                        </button>
                        <button
                          onClick={() => setEditingTeam(null)}
                          className="px-2 py-1 bg-gray-300 text-gray-700 text-xs rounded"
                        >
                          Cancel
                        </button>
                      </div>
                    </div>
                  ) : (
                    <>
                      <h3 className="text-sm font-medium text-gray-900 truncate">{team.name}</h3>
                      {team.description && (
                        <p className="text-xs text-gray-600 mt-1 line-clamp-2">{team.description}</p>
                      )}
                      <p className="text-xs text-gray-500 mt-1">
                        Created {new Date(team.created_at).toLocaleDateString()}
                      </p>
                    </>
                  )}
                </div>
                {editingTeam?.id !== team.id && (
                  <div className="flex space-x-1 ml-2">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        setEditingTeam({ ...team });
                      }}
                      className="p-1 text-gray-500 hover:text-gray-600"
                    >
                      <PencilIcon className="h-4 w-4" />
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        deleteTeam(team.id);
                      }}
                      className="p-1 text-gray-500 hover:text-red-600"
                    >
                      <TrashIcon className="h-4 w-4" />
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Team Details */}
      <div className="flex-1 bg-gray-50">
        {teamDetails ? (
          <div className="h-full flex flex-col">
            <div className="bg-white border-b border-gray-200 p-6">
              <div className="flex items-center justify-between">
                <div>
                  <h1 className="text-xl font-semibold text-gray-900">{teamDetails.name}</h1>
                  {teamDetails.description && (
                    <p className="text-sm text-gray-600 mt-1">{teamDetails.description}</p>
                  )}
                </div>
                <button
                  onClick={() => {
                    setEditingAgent(null);
                    setShowAgentConfig(true);
                  }}
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                >
                  <PlusIcon className="h-4 w-4 mr-2" />
                  Add Agent
                </button>
              </div>
            </div>

            <div className="flex-1 overflow-auto p-6">
              <h2 className="text-lg font-medium text-gray-900 mb-4">Agents</h2>
              {teamDetails.agents && teamDetails.agents.length > 0 ? (
                <div className="grid gap-4 md:grid-cols-2">
                  {teamDetails.agents.map((agent) => (
                    <div key={agent.id} className="bg-white rounded-lg border border-gray-200 p-4">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center">
                            <h3 className="text-sm font-medium text-gray-900">{agent.role}</h3>
                            <span className={`ml-2 inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                              agent.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                            }`}>
                              {agent.is_active ? 'Active' : 'Inactive'}
                            </span>
                          </div>
                          <p className="text-sm text-gray-600 mt-1">{agent.model_id}</p>
                          <p className="text-xs text-gray-600 mt-2 line-clamp-3">{agent.system_prompt}</p>
                          <div className="text-xs text-gray-500 mt-2">
                            Temperature: {agent.temperature} | Max Tokens: {agent.max_tokens}
                          </div>
                        </div>
                        <button
                          onClick={() => {
                            setEditingAgent(agent);
                            setShowAgentConfig(true);
                          }}
                          className="ml-2 p-1 text-gray-500 hover:text-gray-600"
                        >
                          <PencilIcon className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <p className="text-gray-600">No agents configured for this team.</p>
                  <button
                    onClick={() => {
                      setEditingAgent(null);
                      setShowAgentConfig(true);
                    }}
                    className="mt-4 inline-flex items-center px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
                  >
                    <PlusIcon className="h-4 w-4 mr-2" />
                    Add First Agent
                  </button>
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="h-full flex items-center justify-center">
            <div className="text-center">
              <h3 className="text-lg font-medium text-gray-900">Select a Team</h3>
              <p className="text-sm text-gray-600 mt-1">
                Choose a team from the list to view and manage its agents.
              </p>
            </div>
          </div>
        )}
      </div>

      {/* Agent Configuration Modal */}
      {showAgentConfig && teamDetails && (
        <AgentConfiguration
          team={teamDetails}
          agent={editingAgent}
          onSave={handleAgentSave}
          onClose={() => {
            setShowAgentConfig(false);
            setEditingAgent(null);
          }}
        />
      )}
    </div>
  );
};

export default TeamManager;