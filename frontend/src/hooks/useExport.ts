'use client';

import { useState } from 'react';
import { toast } from 'react-hot-toast';

type ExportFormat = 'json' | 'markdown' | 'text';

interface ExportSummary {
  conversation_id: number;
  title: string;
  message_count: number;
  has_team: boolean;
  team_name: string | null;
  agent_count: number;
  total_tokens: number | null;
  total_cost: number | null;
  created_at: string | null;
  formats_available: ExportFormat[];
}

interface UseExportOptions {
  baseUrl?: string;
}

export const useExport = ({ baseUrl = 'http://localhost:8000/api/v1' }: UseExportOptions = {}) => {
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [exportSummary, setExportSummary] = useState<ExportSummary | null>(null);
  const [isLoadingSummary, setIsLoadingSummary] = useState<boolean>(false);

  const getExportSummary = async (conversationId: number): Promise<ExportSummary | null> => {
    setIsLoadingSummary(true);
    try {
      const response = await fetch(`${baseUrl}/export/conversations/${conversationId}/export/summary`);
      
      if (!response.ok) {
        if (response.status === 404) {
          toast.error('Conversation not found');
          return null;
        }
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const summary = await response.json();
      setExportSummary(summary);
      return summary;
    } catch (error) {
      console.error('Failed to get export summary:', error);
      toast.error('Failed to load export information');
      return null;
    } finally {
      setIsLoadingSummary(false);
    }
  };

  const previewExport = async (
    conversationId: number,
    format: ExportFormat,
    pretty: boolean = true
  ): Promise<string | null> => {
    try {
      const params = new URLSearchParams({
        pretty: pretty.toString()
      });

      const response = await fetch(
        `${baseUrl}/export/conversations/${conversationId}/export/${format}/preview?${params}`
      );

      if (!response.ok) {
        if (response.status === 404) {
          toast.error('Conversation not found');
          return null;
        }
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const result = await response.json();
      return result.content;
    } catch (error) {
      console.error('Failed to preview export:', error);
      toast.error('Failed to preview export');
      return null;
    }
  };

  const exportConversation = async (
    conversationId: number,
    format: ExportFormat,
    pretty: boolean = true
  ): Promise<boolean> => {
    setIsExporting(true);
    try {
      const params = new URLSearchParams({
        pretty: pretty.toString()
      });

      const response = await fetch(
        `${baseUrl}/export/conversations/${conversationId}/export/${format}?${params}`
      );

      if (!response.ok) {
        if (response.status === 404) {
          toast.error('Conversation not found');
          return false;
        }
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      // Get filename from Content-Disposition header
      const contentDisposition = response.headers.get('Content-Disposition');
      let filename = `conversation_${conversationId}.${format === 'markdown' ? 'md' : format}`;
      
      if (contentDisposition) {
        const filenameMatch = contentDisposition.match(/filename=\"?(.+?)\"?$/);
        if (filenameMatch) {
          filename = filenameMatch[1];
        }
      }

      // Create download
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

      toast.success(`Conversation exported as ${format.toUpperCase()}`);
      return true;
    } catch (error) {
      console.error('Failed to export conversation:', error);
      toast.error('Failed to export conversation');
      return false;
    } finally {
      setIsExporting(false);
    }
  };

  const exportMultipleFormats = async (
    conversationId: number,
    formats: ExportFormat[],
    pretty: boolean = true
  ): Promise<{ successful: ExportFormat[]; failed: ExportFormat[] }> => {
    setIsExporting(true);
    const successful: ExportFormat[] = [];
    const failed: ExportFormat[] = [];

    try {
      for (const format of formats) {
        const success = await exportConversation(conversationId, format, pretty);
        if (success) {
          successful.push(format);
        } else {
          failed.push(format);
        }
        
        // Small delay between exports to avoid overwhelming the server
        if (formats.length > 1) {
          await new Promise(resolve => setTimeout(resolve, 500));
        }
      }

      if (successful.length > 0) {
        toast.success(`Successfully exported ${successful.length} format(s)`);
      }
      if (failed.length > 0) {
        toast.error(`Failed to export ${failed.length} format(s)`);
      }

      return { successful, failed };
    } finally {
      setIsExporting(false);
    }
  };

  const clearSummary = () => {
    setExportSummary(null);
  };

  return {
    // State
    isExporting,
    exportSummary,
    isLoadingSummary,

    // Methods
    getExportSummary,
    previewExport,
    exportConversation,
    exportMultipleFormats,
    clearSummary,

    // Utils
    formatFileSize: (bytes: number) => {
      if (bytes === 0) return '0 Bytes';
      const k = 1024;
      const sizes = ['Bytes', 'KB', 'MB', 'GB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },

    formatDate: (dateString: string | null) => {
      if (!dateString) return 'Unknown';
      return new Date(dateString).toLocaleString();
    },

    getFormatDescription: (format: ExportFormat) => {
      switch (format) {
        case 'json':
          return 'Structured data format, suitable for backup and data processing';
        case 'markdown':
          return 'Human-readable format with formatting, great for documentation';
        case 'text':
          return 'Plain text format, compatible with any text editor';
        default:
          return 'Export format';
      }
    },

    getFormatIcon: (format: ExportFormat) => {
      switch (format) {
        case 'json':
          return '{ }';
        case 'markdown':
          return '# ';
        case 'text':
          return 'T';
        default:
          return '📄';
      }
    }
  };
};