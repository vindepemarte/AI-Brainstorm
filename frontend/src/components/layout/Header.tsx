import { ChevronDownIcon } from '@heroicons/react/24/outline';
import { Menu } from '@headlessui/react';

type View = 'chat' | 'teams' | 'history';

interface HeaderProps {
  currentView: View;
  currentConversation: any;
  currentTeam: any;
  onTeamSelect: (team: any) => void;
  teams: Array<{
    id: number;
    name: string;
    description?: string;
  }>;
}

const Header = ({ 
  currentView, 
  currentConversation, 
  currentTeam, 
  onTeamSelect, 
  teams 
}: HeaderProps) => {
  const getTitle = () => {
    switch (currentView) {
      case 'chat':
        return currentConversation?.title || 'New Conversation';
      case 'teams':
        return 'Team Management';
      case 'history':
        return 'Conversation History';
      default:
        return 'AI Collaboration Platform';
    }
  };

  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <h1 className="text-xl font-semibold text-gray-900">{getTitle()}</h1>
          {currentView === 'chat' && currentTeam && (
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
              {currentTeam.name}
            </span>
          )}
        </div>

        {currentView === 'chat' && (
          <div className="flex items-center space-x-4">
            {/* Team Selector */}
            <Menu as="div" className="relative inline-block text-left">
              <Menu.Button className="inline-flex justify-center items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500">
                {currentTeam ? currentTeam.name : 'Select Team'}
                <ChevronDownIcon className="ml-2 h-4 w-4" />
              </Menu.Button>

              <Menu.Items className="origin-top-right absolute right-0 mt-2 w-56 rounded-md shadow-lg bg-white ring-1 ring-black ring-opacity-5 focus:outline-none z-10">
                <div className="py-1">
                  <Menu.Item>
                    {({ active }) => (
                      <button
                        onClick={() => onTeamSelect(null)}
                        className={`${
                          active ? 'bg-gray-100 text-gray-900' : 'text-gray-700'
                        } block px-4 py-2 text-sm w-full text-left`}
                      >
                        No Team (Quick Mode)
                      </button>
                    )}
                  </Menu.Item>
                  {teams.map((team) => (
                    <Menu.Item key={team.id}>
                      {({ active }) => (
                        <button
                          onClick={() => onTeamSelect(team)}
                          className={`${
                            active ? 'bg-gray-100 text-gray-900' : 'text-gray-700'
                          } block px-4 py-2 text-sm w-full text-left`}
                        >
                          <div>
                            <div className="font-medium">{team.name}</div>
                            {team.description && (
                              <div className="text-xs text-gray-600 truncate">
                                {team.description}
                              </div>
                            )}
                          </div>
                        </button>
                      )}
                    </Menu.Item>
                  ))}
                </div>
              </Menu.Items>
            </Menu>
          </div>
        )}
      </div>
    </header>
  );
};

export default Header;