'use client';

import { useState, useEffect } from 'react';
import { Toaster } from 'react-hot-toast';
import Header from '@/components/layout/Header';
import Sidebar from '@/components/layout/Sidebar';
import ChatInterface from '@/components/chat/ChatInterface';
import TeamManager from '@/components/teams/TeamManager';
import ConversationHistory from '@/components/conversations/ConversationHistory';

type View = 'chat' | 'teams' | 'history';

interface Conversation {
  id: number;
  title: string;
  team_id?: number;
  created_at: string;
  updated_at: string;
}

interface Team {
  id: number;
  name: string;
  description?: string;
  created_at: string;
  updated_at: string;
}

export default function Home() {
  const [currentView, setCurrentView] = useState<View>('chat');
  const [currentConversation, setCurrentConversation] = useState<Conversation | null>(null);
  const [currentTeam, setCurrentTeam] = useState<Team | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [teams, setTeams] = useState<Team[]>([]);

  // Initialize with a default conversation
  useEffect(() => {
    createNewConversation();
    loadTeams();
  }, []);

  const createNewConversation = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/conversations/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title: `New Conversation ${new Date().toLocaleTimeString()}`,
          team_id: currentTeam?.id || null,
        }),
      });

      if (response.ok) {
        const newConversation = await response.json();
        setCurrentConversation(newConversation);
        setConversations(prev => [newConversation, ...prev]);
      }
    } catch (error) {
      console.error('Failed to create conversation:', error);
    }
  };

  const loadConversations = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/conversations/');
      if (response.ok) {
        const data = await response.json();
        setConversations(data);
      }
    } catch (error) {
      console.error('Failed to load conversations:', error);
    }
  };

  const loadTeams = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/teams/');
      if (response.ok) {
        const data = await response.json();
        setTeams(data);
      }
    } catch (error) {
      console.error('Failed to load teams:', error);
    }
  };

  const selectConversation = (conversation: Conversation) => {
    setCurrentConversation(conversation);
    setCurrentView('chat');
  };

  const selectTeam = (team: Team) => {
    setCurrentTeam(team);
  };

  const renderMainContent = () => {
    switch (currentView) {
      case 'chat':
        return (
          <ChatInterface
            conversation={currentConversation}
            team={currentTeam}
            onNewConversation={createNewConversation}
          />
        );
      case 'teams':
        return (
          <TeamManager
            teams={teams}
            onTeamSelect={selectTeam}
            onTeamUpdate={loadTeams}
            selectedTeam={currentTeam}
          />
        );
      case 'history':
        return (
          <ConversationHistory
            conversations={conversations}
            onConversationSelect={selectConversation}
            onRefresh={loadConversations}
          />
        );
      default:
        return null;
    }
  };

  return (
    <div className="flex h-screen bg-gray-50">
      <Toaster 
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#363636',
            color: '#fff',
          },
        }}
      />
      
      <Sidebar
        currentView={currentView}
        onViewChange={setCurrentView}
        conversations={conversations.slice(0, 10)} // Show recent conversations
        onConversationSelect={selectConversation}
        onNewConversation={createNewConversation}
        currentConversation={currentConversation}
      />
      
      <div className="flex-1 flex flex-col">
        <Header
          currentView={currentView}
          currentConversation={currentConversation}
          currentTeam={currentTeam}
          onTeamSelect={selectTeam}
          teams={teams}
        />
        
        <main className="flex-1 overflow-hidden">
          {renderMainContent()}
        </main>
      </div>
    </div>
  );
}