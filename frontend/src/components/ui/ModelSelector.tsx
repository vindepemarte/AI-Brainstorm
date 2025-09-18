'use client';

import { useState, useEffect } from 'react';
import { ChevronDownIcon, CheckIcon } from '@heroicons/react/24/outline';

interface Model {
  id: string;
  name: string;
  description: string;
  context_length: number;
  pricing: {
    prompt: string;
    completion: string;
  };
}

interface ModelSelectorProps {
  selectedModel: string;
  onModelChange: (modelId: string) => void;
  className?: string;
  showPopularFirst?: boolean; // Option to show popular models first
}

const ModelSelector = ({ selectedModel, onModelChange, className = '', showPopularFirst = false }: ModelSelectorProps) => {
  const [models, setModels] = useState<Model[]>([]);
  const [isOpen, setIsOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [showAllModels, setShowAllModels] = useState(false);

  useEffect(() => {
    loadModels();
  }, []);

  const loadModels = async () => {
    try {
      // Load all models instead of just popular ones
      const response = await fetch('http://localhost:8000/api/v1/models/');
      if (response.ok) {
        const data = await response.json();
        setModels(data);
      }
    } catch (error) {
      console.error('Failed to load models:', error);
    } finally {
      setLoading(false);
    }
  };

  const selectedModelData = models.find(m => m.id === selectedModel);

  // Filter models based on search term
  const filteredModels = models.filter(model => {
    if (!searchTerm) return true;
    const searchLower = searchTerm.toLowerCase();
    return (
      model.name.toLowerCase().includes(searchLower) ||
      model.id.toLowerCase().includes(searchLower) ||
      model.description.toLowerCase().includes(searchLower)
    );
  });

  // Show popular models first, then all models
  const popularModelIds = [
    'anthropic/claude-3.5-sonnet',
    'anthropic/claude-3-haiku', 
    'openai/gpt-4o',
    'openai/gpt-4o-mini',
    'openai/gpt-3.5-turbo',
    'meta-llama/llama-3.1-8b-instruct',
    'meta-llama/llama-3.1-70b-instruct',
    'google/gemini-flash-1.5',
    'mistralai/mistral-7b-instruct',
    'mistralai/mixtral-8x7b-instruct'
  ];

  const sortedModels = (showAllModels && !showPopularFirst) || searchTerm 
    ? filteredModels.sort((a, b) => a.name.localeCompare(b.name))
    : [
        ...filteredModels.filter(m => popularModelIds.includes(m.id)),
        ...filteredModels.filter(m => !popularModelIds.includes(m.id))
      ];

  const formatPrice = (price: string) => {
    const num = parseFloat(price);
    if (num === 0) return 'Free';
    if (num < 0.000001) return `$${(num * 1000000).toFixed(2)}/1M`;
    if (num < 0.001) return `$${(num * 1000).toFixed(3)}/1K`;
    return `$${num.toFixed(4)}`;
  };

  if (loading) {
    return (
      <div className={`animate-pulse bg-gray-200 rounded-md h-10 ${className}`}>
        <div className="h-full bg-gray-300 rounded"></div>
      </div>
    );
  }

  return (
    <div className={`relative ${className}`}>
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="w-full bg-white border border-gray-300 rounded-md px-3 py-2 text-left text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
      >
        <div className="flex items-center justify-between">
          <div className="flex-1 min-w-0">
            <div className="font-medium text-gray-900 truncate">
              {selectedModelData?.name || selectedModel || 'Select a model'}
            </div>
            {selectedModelData && (
              <div className="text-xs text-gray-600 truncate">
                {formatPrice(selectedModelData.pricing.prompt)}/prompt • {formatPrice(selectedModelData.pricing.completion)}/completion
              </div>
            )}
          </div>
          <ChevronDownIcon 
            className={`ml-2 h-4 w-4 text-gray-600 transition-transform ${
              isOpen ? 'transform rotate-180' : ''
            }`} 
          />
        </div>
      </button>

      {isOpen && (
        <div className="absolute z-50 mt-1 w-full bg-white border border-gray-300 rounded-md shadow-lg max-h-80 overflow-hidden">
          {/* Search input */}
          <div className="p-3 border-b border-gray-200">
            <input
              type="text"
              placeholder="Search models..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              autoFocus
            />
          </div>
          
          {/* Show all toggle */}
          {showPopularFirst && (
            <div className="p-2 border-b border-gray-200">
              <button
                type="button"
                onClick={() => setShowAllModels(!showAllModels)}
                className="text-xs text-blue-600 hover:text-blue-800"
              >
                {showAllModels ? `Hide less popular models (${models.length - popularModelIds.length} hidden)` : `Show all ${models.length} models`}
              </button>
            </div>
          )}

          {/* Models list */}
          <div className="max-h-64 overflow-auto">
            {sortedModels.length === 0 ? (
              <div className="px-3 py-4 text-sm text-gray-600 text-center">
                No models found matching "{searchTerm}"
              </div>
            ) : (
              sortedModels.map((model, index) => {
                const isPopular = popularModelIds.includes(model.id);
                return (
                  <button
                    key={model.id}
                    onClick={() => {
                      onModelChange(model.id);
                      setIsOpen(false);
                      setSearchTerm('');
                    }}
                    className="w-full px-3 py-2 text-left hover:bg-gray-50 focus:outline-none focus:bg-gray-50 border-b border-gray-100 last:border-b-0"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center space-x-2">
                          <div className="font-medium text-gray-900 truncate">
                            {model.name}
                          </div>
                          {isPopular && showPopularFirst && !showAllModels && !searchTerm && (
                            <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800">
                              Popular
                            </span>
                          )}
                        </div>
                        <div className="text-xs text-gray-600 truncate mt-1">
                          {model.description.substring(0, 100)}{model.description.length > 100 ? '...' : ''}
                        </div>
                        <div className="text-xs text-gray-600 mt-1">
                          {formatPrice(model.pricing.prompt)}/prompt • {formatPrice(model.pricing.completion)}/completion • {model.context_length.toLocaleString()} tokens
                        </div>
                      </div>
                      {selectedModel === model.id && (
                        <CheckIcon className="ml-2 h-4 w-4 text-blue-600 flex-shrink-0" />
                      )}
                    </div>
                  </button>
                );
              })
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ModelSelector;