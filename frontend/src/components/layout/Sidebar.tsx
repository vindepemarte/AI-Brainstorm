import { ChatBubbleLeftRightIcon, UserGroupIcon, ClockIcon, Cog6ToothIcon } from '@heroicons/react/24/outline';
import { PlusIcon } from '@heroicons/react/24/solid';

type View = 'chat' | 'teams' | 'history';

interface SidebarProps {
  currentView: View;
  onViewChange: (view: View) => void;
  conversations: Array<{
    id: number;
    title: string;
    updated_at: string;
  }>;
  onConversationSelect: (conversation: any) => void;
  onNewConversation: () => void;
  currentConversation: any;
}

const Sidebar = ({ 
  currentView, 
  onViewChange, 
  conversations, 
  onConversationSelect, 
  onNewConversation,
  currentConversation 
}: SidebarProps) => {
  const menuItems = [
    { id: 'chat', label: 'Chat', icon: ChatBubbleLeftRightIcon },
    { id: 'teams', label: 'Teams', icon: UserGroupIcon },
    { id: 'history', label: 'History', icon: ClockIcon },
  ];

  return (
    <div className="w-64 bg-white border-r border-gray-200 flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-200">
        <h1 className="text-lg font-semibold text-gray-900">AI Collaboration</h1>
        <button
          onClick={onNewConversation}
          className="mt-2 w-full flex items-center justify-center px-3 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
        >
          <PlusIcon className="h-4 w-4 mr-2" />
          New Chat
        </button>
      </div>

      {/* Navigation */}
      <nav className="p-2">
        {menuItems.map((item) => {
          const Icon = item.icon;
          return (
            <button
              key={item.id}
              onClick={() => onViewChange(item.id as View)}
              className={`w-full flex items-center px-3 py-2 rounded-md text-sm font-medium mb-1 transition-colors ${
                currentView === item.id
                  ? 'bg-blue-100 text-blue-700'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
              }`}
            >
              <Icon className="h-5 w-5 mr-3" />
              {item.label}
            </button>
          );
        })}
      </nav>

      {/* Recent Conversations */}
      {currentView === 'chat' && conversations.length > 0 && (
        <div className="flex-1 overflow-auto p-2">
          <div className="text-xs font-medium text-gray-600 uppercase tracking-wide mb-2">
            Recent
          </div>
          <div className="space-y-1">
            {conversations.map((conversation) => (
              <button
                key={conversation.id}
                onClick={() => onConversationSelect(conversation)}
                className={`w-full text-left px-3 py-2 rounded-md text-sm transition-colors ${
                  currentConversation?.id === conversation.id
                    ? 'bg-gray-100 text-gray-900'
                    : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }`}
              >
                <div className="truncate">{conversation.title}</div>
                <div className="text-xs text-gray-600 mt-1">
                  {new Date(conversation.updated_at).toLocaleDateString()}
                </div>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default Sidebar;