'use client';

import { useState } from 'react';
import { EyeIcon, XMarkIcon } from '@heroicons/react/24/outline';

interface TraceViewerProps {
  traceId: string;
  traceUrl?: string;
  onClose: () => void;
}

const TraceViewer = ({ traceId, traceUrl, onClose }: TraceViewerProps) => {
  const [isLoading, setIsLoading] = useState(false);

  const openInLangSmith = () => {
    if (traceUrl) {
      window.open(traceUrl, '_blank');
    } else {
      // Fallback URL construction
      const defaultUrl = `https://smith.langchain.com/projects/ai-collaboration-platform/traces/${traceId}`;
      window.open(defaultUrl, '_blank');
    }
  };

  const copyTraceId = async () => {
    try {
      await navigator.clipboard.writeText(traceId);
      // You could add a toast notification here
    } catch (error) {
      console.error('Failed to copy trace ID:', error);
    }
  };

  const copyTraceUrl = async () => {
    const url = traceUrl || `https://smith.langchain.com/projects/ai-collaboration-platform/traces/${traceId}`;
    try {
      await navigator.clipboard.writeText(url);
      // You could add a toast notification here
    } catch (error) {
      console.error('Failed to copy trace URL:', error);
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-20 mx-auto p-5 border w-11/12 max-w-4xl shadow-lg rounded-md bg-white">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-gray-900">Execution Trace</h3>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-600"
          >
            <XMarkIcon className="h-6 w-6" />
          </button>
        </div>

        <div className="space-y-4">
          {/* Trace Information */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h4 className="text-sm font-medium text-gray-900 mb-3">Trace Information</h4>
            <div className="grid grid-cols-1 gap-3">
              <div>
                <label className="block text-xs font-medium text-gray-600 uppercase tracking-wide">
                  Trace ID
                </label>
                <div className="mt-1 flex items-center space-x-2">
                  <code className="flex-1 px-2 py-1 bg-white border border-gray-300 rounded text-sm font-mono">
                    {traceId}
                  </code>
                  <button
                    onClick={copyTraceId}
                    className="px-2 py-1 text-xs bg-gray-200 hover:bg-gray-300 rounded"
                  >
                    Copy
                  </button>
                </div>
              </div>
              
              {traceUrl && (
                <div>
                  <label className="block text-xs font-medium text-gray-600 uppercase tracking-wide">
                    Trace URL
                  </label>
                  <div className="mt-1 flex items-center space-x-2">
                    <code className="flex-1 px-2 py-1 bg-white border border-gray-300 rounded text-sm font-mono truncate">
                      {traceUrl}
                    </code>
                    <button
                      onClick={copyTraceUrl}
                      className="px-2 py-1 text-xs bg-gray-200 hover:bg-gray-300 rounded"
                    >
                      Copy
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* LangSmith Integration */}
          <div className="bg-blue-50 rounded-lg p-4">
            <h4 className="text-sm font-medium text-blue-900 mb-3">LangSmith Integration</h4>
            <p className="text-sm text-blue-700 mb-4">
              View detailed execution traces, performance metrics, and debugging information in LangSmith.
            </p>
            
            <div className="space-y-3">
              <button
                onClick={openInLangSmith}
                className="w-full flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                <EyeIcon className="h-4 w-4 mr-2" />
                Open in LangSmith
              </button>
              
              <div className="text-xs text-blue-600">
                <p><strong>What you'll see in LangSmith:</strong></p>
                <ul className="list-disc list-inside mt-1 space-y-1">
                  <li>Complete execution flow of all agents</li>
                  <li>Individual agent performance metrics</li>
                  <li>Token usage and cost breakdown</li>
                  <li>Input/output for each step</li>
                  <li>Error logs and debugging information</li>
                  <li>Timeline and latency analysis</li>
                </ul>
              </div>
            </div>
          </div>

          {/* Trace Analysis */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h4 className="text-sm font-medium text-gray-900 mb-3">Trace Analysis</h4>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-gray-900">Multi-Agent</div>
                <div className="text-sm text-gray-600">Workflow Type</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">Live</div>
                <div className="text-sm text-gray-600">Trace Status</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">Available</div>
                <div className="text-sm text-gray-600">Data Status</div>
              </div>
            </div>
          </div>

          {/* Embedded Viewer Placeholder */}
          <div className="bg-white border-2 border-dashed border-gray-300 rounded-lg p-8">
            <div className="text-center">
              <EyeIcon className="mx-auto h-12 w-12 text-gray-500" />
              <h4 className="mt-2 text-lg font-medium text-gray-900">Trace Visualization</h4>
              <p className="mt-1 text-sm text-gray-600">
                For the best viewing experience, open the trace in LangSmith to see:
              </p>
              <ul className="mt-2 text-sm text-gray-600 text-left max-w-md mx-auto">
                <li>• Interactive execution graph</li>
                <li>• Real-time performance metrics</li>
                <li>• Detailed step-by-step breakdown</li>
                <li>• Error highlighting and debugging tools</li>
              </ul>
              <button
                onClick={openInLangSmith}
                className="mt-4 inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                <EyeIcon className="h-4 w-4 mr-2" />
                View in LangSmith
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TraceViewer;