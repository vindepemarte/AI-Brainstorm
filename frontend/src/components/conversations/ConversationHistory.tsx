'use client';

import { useState, useEffect } from 'react';
import { MagnifyingGlassIcon, TrashIcon } from '@heroicons/react/24/outline';
import { toast } from 'react-hot-toast';

interface Conversation {
  id: number;
  title: string;
  team_id?: number;
  created_at: string;
  updated_at: string;
}

interface ConversationHistoryProps {
  conversations: Conversation[];
  onConversationSelect: (conversation: Conversation) => void;
  onRefresh: () => void;
}

const ConversationHistory = ({ conversations: propConversations, onConversationSelect, onRefresh }: ConversationHistoryProps) => {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    loadConversations();
  }, []);

  useEffect(() => {
    setConversations(propConversations);
  }, [propConversations]);

  const loadConversations = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/conversations/');
      if (response.ok) {
        const data = await response.json();
        setConversations(data);
        onRefresh();
      }
    } catch (error) {
      console.error('Failed to load conversations:', error);
      toast.error('Failed to load conversations');
    } finally {
      setIsLoading(false);
    }
  };

  const searchConversations = async () => {
    if (!searchQuery.trim()) {
      loadConversations();
      return;
    }

    setIsLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/conversations/search/?query=${encodeURIComponent(searchQuery)}`);
      if (response.ok) {
        const data = await response.json();
        setConversations(data);
      }
    } catch (error) {
      console.error('Failed to search conversations:', error);
      toast.error('Failed to search conversations');
    } finally {
      setIsLoading(false);
    }
  };

  const deleteConversation = async (conversationId: number) => {
    if (!confirm('Are you sure you want to delete this conversation? This action cannot be undone.')) {
      return;
    }

    try {
      const response = await fetch(`http://localhost:8000/api/v1/conversations/${conversationId}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        toast.success('Conversation deleted successfully');
        setConversations(prev => prev.filter(conv => conv.id !== conversationId));
        onRefresh();
      } else {
        toast.error('Failed to delete conversation');
      }
    } catch (error) {
      console.error('Failed to delete conversation:', error);
      toast.error('Failed to delete conversation');
    }
  };

  const filteredConversations = conversations.filter(conversation =>
    conversation.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now.getTime() - date.getTime());
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 1) {
      return 'Today';
    } else if (diffDays === 2) {
      return 'Yesterday';
    } else if (diffDays <= 7) {
      return `${diffDays - 1} days ago`;
    } else {
      return date.toLocaleDateString();
    }
  };

  const groupConversationsByDate = (conversations: Conversation[]) => {
    const groups: { [key: string]: Conversation[] } = {};
    
    conversations.forEach(conversation => {
      const dateKey = formatDate(conversation.updated_at);
      if (!groups[dateKey]) {
        groups[dateKey] = [];
      }
      groups[dateKey].push(conversation);
    });

    return groups;
  };

  const conversationGroups = groupConversationsByDate(filteredConversations);

  return (
    <div className="flex-1 bg-white">
      {/* Header */}
      <div className="border-b border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-2xl font-semibold text-gray-900">Conversation History</h1>
          <button
            onClick={loadConversations}
            disabled={isLoading}
            className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50"
          >
            {isLoading ? 'Loading...' : 'Refresh'}
          </button>
        </div>

        {/* Search */}
        <div className="relative">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <MagnifyingGlassIcon className="h-5 w-5 text-gray-500" />
          </div>
          <input
            type="text"
            placeholder="Search conversations..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && searchConversations()}
            className="block w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md leading-5 bg-white placeholder-gray-600 focus:outline-none focus:placeholder-gray-500 focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
          />
        </div>
      </div>

      {/* Conversations List */}
      <div className="flex-1 overflow-auto">
        {isLoading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          </div>
        ) : Object.keys(conversationGroups).length > 0 ? (
          <div className="p-6">
            {Object.entries(conversationGroups).map(([dateGroup, groupConversations]) => (
              <div key={dateGroup} className="mb-8">
                <h2 className="text-sm font-medium text-gray-600 uppercase tracking-wide mb-3">
                  {dateGroup}
                </h2>
                <div className="space-y-3">
                  {groupConversations.map((conversation) => (
                    <div
                      key={conversation.id}
                      className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer group"
                      onClick={() => onConversationSelect(conversation)}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1 min-w-0">
                          <h3 className="text-sm font-medium text-gray-900 truncate group-hover:text-blue-600">
                            {conversation.title}
                          </h3>
                          <div className="mt-2 flex items-center text-xs text-gray-600 space-x-4">
                            <span>
                              Updated {new Date(conversation.updated_at).toLocaleString()}
                            </span>
                            <span>
                              Created {new Date(conversation.created_at).toLocaleString()}
                            </span>
                            {conversation.team_id && (
                              <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                                Team: {conversation.team_id}
                              </span>
                            )}
                          </div>
                        </div>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            deleteConversation(conversation.id);
                          }}
                          className="ml-4 p-1 text-gray-500 hover:text-red-600 opacity-0 group-hover:opacity-100 transition-opacity"
                        >
                          <TrashIcon className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <h3 className="text-lg font-medium text-gray-900">No conversations found</h3>
              <p className="text-sm text-gray-600 mt-1">
                {searchQuery ? 'Try adjusting your search terms.' : 'Start a conversation to see it here.'}
              </p>
              {searchQuery && (
                <button
                  onClick={() => {
                    setSearchQuery('');
                    loadConversations();
                  }}
                  className="mt-4 text-sm text-blue-600 hover:text-blue-500"
                >
                  Clear search
                </button>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ConversationHistory;