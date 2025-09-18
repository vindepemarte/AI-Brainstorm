'use client';

import { useState, useEffect, useRef } from 'react';
import { PaperAirplaneIcon, EyeIcon, SparklesIcon } from '@heroicons/react/24/outline';
import { toast } from 'react-hot-toast';
import ModelSelector from '../ui/ModelSelector';

interface Message {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  created_at: string;
  token_count?: number;
  cost?: number;
  langsmith_trace_id?: string;
}

interface ChatInterfaceProps {
  conversation: any;
  team: any;
  onNewConversation: () => void;
}

const ChatInterface = ({ conversation, team, onNewConversation }: ChatInterfaceProps) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [useCollaboration, setUseCollaboration] = useState(true);
  const [selectedModel, setSelectedModel] = useState('openai/gpt-3.5-turbo');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (conversation?.id) {
      loadMessages();
    } else {
      setMessages([]);
    }
  }, [conversation?.id]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadMessages = async () => {
    if (!conversation?.id) return;

    try {
      const response = await fetch(`http://localhost:8000/api/v1/messages/?conversation_id=${conversation.id}`);
      if (response.ok) {
        const data = await response.json();
        setMessages(data);
      }
    } catch (error) {
      console.error('Failed to load messages:', error);
      toast.error('Failed to load conversation history');
    }
  };

  const sendMessage = async () => {
    if (!inputValue.trim() || !conversation?.id) return;

    const userMessage = inputValue.trim();
    setInputValue('');
    setIsLoading(true);

    // Add user message to UI immediately
    const tempUserMessage: Message = {
      id: Date.now(),
      role: 'user',
      content: userMessage,
      created_at: new Date().toISOString(),
    };
    setMessages(prev => [...prev, tempUserMessage]);

    try {
      let endpoint = 'http://localhost:8000/api/v1/collaborate/';
      let payload: any;

      if (useCollaboration && team) {
        // Use full collaboration workflow
        endpoint += '';
        payload = {
          conversation_id: conversation.id,
          message: userMessage,
          team_id: team.id,
          max_iterations: 3
        };
      } else {
        // Use quick response
        endpoint += 'quick';
        payload = {
          conversation_id: conversation.id,
          message: userMessage,
          model_id: selectedModel
        };
      }

      console.log('Sending request to:', endpoint);
      console.log('Payload:', payload);

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });

      console.log('Response status:', response.status);
      console.log('Response headers:', response.headers);

      if (!response.ok) {
        const errorText = await response.text();
        console.error('Error response:', errorText);
        throw new Error(`HTTP error! status: ${response.status}, body: ${errorText}`);
      }

      const result = await response.json();

      // Add assistant message
      const assistantMessage: Message = {
        id: result.message_id,
        role: 'assistant',
        content: result.final_response,
        created_at: new Date().toISOString(),
        token_count: result.total_tokens,
        cost: result.total_cost,
        langsmith_trace_id: result.trace_id,
      };

      setMessages(prev => [...prev.slice(0, -1), tempUserMessage, assistantMessage]);

      if (result.trace_url) {
        toast.success('Response generated with tracing', {
          duration: 6000,
        });
      }

    } catch (error) {
      console.error('Failed to send message:', error);
      toast.error('Failed to send message. Please try again.');
      // Remove the temporary user message on error
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  const openTrace = (traceId: string) => {
    if (traceId) {
      const traceUrl = `https://smith.langchain.com/projects/ai-collaboration-platform/traces/${traceId}`;
      window.open(traceUrl, '_blank');
    }
  };

  if (!conversation) {
    return (
      <div className="flex-1 flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <SparklesIcon className="mx-auto h-12 w-12 text-gray-500" />
          <h3 className="mt-2 text-sm font-medium text-gray-900">No conversation selected</h3>
          <p className="mt-1 text-sm text-gray-600">
            Start a new conversation to begin collaborating with AI agents.
          </p>
          <div className="mt-6">
            <button
              onClick={onNewConversation}
              className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              <SparklesIcon className="h-4 w-4 mr-2" />
              Start New Chat
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col">
      {/* Chat Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="flex items-center">
              <input
                type="checkbox"
                id="collaboration-mode"
                checked={useCollaboration}
                onChange={(e) => setUseCollaboration(e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <label htmlFor="collaboration-mode" className="ml-2 text-sm text-gray-700">
                Multi-Agent Collaboration
              </label>
            </div>
            {!team && useCollaboration && (
              <span className="text-xs text-amber-600">
                Select a team to enable collaboration
              </span>
            )}
          </div>
          <div className="flex items-center space-x-4">
            {!useCollaboration && (
              <div className="flex items-center space-x-2">
                <label className="text-sm text-gray-700">Model:</label>
                <ModelSelector 
                  selectedModel={selectedModel}
                  onModelChange={setSelectedModel}
                  className="w-64"
                  showPopularFirst={true}
                />
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4" style={{ maxHeight: 'calc(100vh - 200px)' }}>
        {messages.length === 0 ? (
          <div className="text-center text-gray-800">
            <p>No messages yet. Start the conversation!</p>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-3xl rounded-lg px-4 py-2 ${
                  message.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-white border border-gray-200 text-gray-900'
                }`}
              >
                <div className="whitespace-pre-wrap">{message.content}</div>
                <div className={`text-xs mt-2 flex items-center justify-between ${
                  message.role === 'user' ? 'text-blue-100' : 'text-gray-600'
                }`}>
                  <span>{formatTimestamp(message.created_at)}</span>
                  <div className="flex items-center space-x-2">
                    {message.token_count && (
                      <span>{message.token_count} tokens</span>
                    )}
                    {message.cost && (
                      <span>${Number(message.cost).toFixed(4)}</span>
                    )}
                    {message.langsmith_trace_id && (
                      <button
                        onClick={() => openTrace(message.langsmith_trace_id!)}
                        className="hover:text-blue-500"
                        title="View trace"
                      >
                        <EyeIcon className="h-3 w-3" />
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
        {isLoading && (
          <div className="flex justify-start">
            <div className="max-w-3xl rounded-lg px-4 py-2 bg-white border border-gray-200">
              <div className="flex items-center space-x-2">
                <div className="animate-pulse flex space-x-1">
                  <div className="h-2 w-2 bg-gray-400 rounded-full animate-bounce"></div>
                  <div className="h-2 w-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                  <div className="h-2 w-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                </div>
                <span className="text-sm text-gray-600">
                  {useCollaboration && team ? 'Agents collaborating...' : 'Generating response...'}
                </span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="bg-white border-t border-gray-200 px-6 py-4">
        <div className="flex space-x-4">
          <div className="flex-1">
            <textarea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message..."
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows={1}
              disabled={isLoading}
            />
          </div>
          <button
            onClick={sendMessage}
            disabled={!inputValue.trim() || isLoading}
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <PaperAirplaneIcon className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;