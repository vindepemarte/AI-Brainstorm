import React from 'react'
import { screen, fireEvent } from '@testing-library/react'
import { render, createMockTeam, createMockConversation } from '../../utils/test-utils'
import Header from '../../../components/layout/Header'

describe('Header Component', () => {
  const mockOnTeamSelect = jest.fn()
  const mockTeams = [
    createMockTeam({ id: 1, name: 'Research Team', description: 'For research tasks' }),
    createMockTeam({ id: 2, name: 'Creative Team', description: 'For creative work' }),
  ]

  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders chat view title with conversation', () => {
    const mockConversation = createMockConversation({ title: 'Test Conversation' })
    
    render(
      <Header
        currentView="chat"
        currentConversation={mockConversation}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    expect(screen.getByText('Test Conversation')).toBeInTheDocument()
  })

  it('renders default title for new conversation', () => {
    render(
      <Header
        currentView="chat"
        currentConversation={null}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    expect(screen.getByText('New Conversation')).toBeInTheDocument()
  })

  it('renders teams view title', () => {
    render(
      <Header
        currentView="teams"
        currentConversation={null}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    expect(screen.getByText('Team Management')).toBeInTheDocument()
  })

  it('renders history view title', () => {
    render(
      <Header
        currentView="history"
        currentConversation={null}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    expect(screen.getByText('Conversation History')).toBeInTheDocument()
  })

  it('displays current team badge in chat view', () => {
    const mockTeam = createMockTeam({ name: 'Active Team' })
    const mockConversation = createMockConversation()
    
    render(
      <Header
        currentView="chat"
        currentConversation={mockConversation}
        currentTeam={mockTeam}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    // Check if the badge is displayed (it should be the first instance with the specific styling)
    const badge = screen.getAllByText('Active Team')[0]
    expect(badge).toBeInTheDocument()
    expect(badge).toHaveClass('bg-blue-100', 'text-blue-800')
  })

  it('shows team selector in chat view', () => {
    render(
      <Header
        currentView="chat"
        currentConversation={createMockConversation()}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    expect(screen.getByText('Select Team')).toBeInTheDocument()
  })

  it('shows current team name in selector when team is selected', () => {
    const mockTeam = createMockTeam({ name: 'Selected Team' })
    
    render(
      <Header
        currentView="chat"
        currentConversation={createMockConversation()}
        currentTeam={mockTeam}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    // The team name should appear twice: once in badge, once in selector
    expect(screen.getAllByText('Selected Team')).toHaveLength(2)
  })

  it('does not show team selector in non-chat views', () => {
    render(
      <Header
        currentView="teams"
        currentConversation={null}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    expect(screen.queryByText('Select Team')).not.toBeInTheDocument()
  })

  it('opens team dropdown menu when clicked', () => {
    render(
      <Header
        currentView="chat"
        currentConversation={createMockConversation()}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    // Click on team selector
    fireEvent.click(screen.getByText('Select Team'))

    // Check if dropdown options are visible
    expect(screen.getByText('No Team (Quick Mode)')).toBeInTheDocument()
    expect(screen.getByText('Research Team')).toBeInTheDocument()
    expect(screen.getByText('Creative Team')).toBeInTheDocument()
  })

  it('displays team descriptions in dropdown', () => {
    render(
      <Header
        currentView="chat"
        currentConversation={createMockConversation()}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    // Open dropdown
    fireEvent.click(screen.getByText('Select Team'))

    expect(screen.getByText('For research tasks')).toBeInTheDocument()
    expect(screen.getByText('For creative work')).toBeInTheDocument()
  })

  it('calls onTeamSelect when team is selected', () => {
    render(
      <Header
        currentView="chat"
        currentConversation={createMockConversation()}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    // Open dropdown and select a team
    fireEvent.click(screen.getByText('Select Team'))
    fireEvent.click(screen.getByText('Research Team'))

    expect(mockOnTeamSelect).toHaveBeenCalledWith(mockTeams[0])
  })

  it('calls onTeamSelect with null when "No Team" is selected', () => {
    render(
      <Header
        currentView="chat"
        currentConversation={createMockConversation()}
        currentTeam={mockTeams[0]}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    // Open dropdown and select "No Team" - click on the button (selector)
    const teamButton = screen.getAllByText('Research Team')[1] // Get the button, not the badge
    fireEvent.click(teamButton)
    fireEvent.click(screen.getByText('No Team (Quick Mode)'))

    expect(mockOnTeamSelect).toHaveBeenCalledWith(null)
  })

  it('handles empty teams array', () => {
    render(
      <Header
        currentView="chat"
        currentConversation={createMockConversation()}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={[]}
      />
    )

    // Open dropdown
    fireEvent.click(screen.getByText('Select Team'))

    // Should only show "No Team" option
    expect(screen.getByText('No Team (Quick Mode)')).toBeInTheDocument()
    expect(screen.queryByText('Research Team')).not.toBeInTheDocument()
  })

  it('handles teams without descriptions', () => {
    const teamsWithoutDesc = [
      createMockTeam({ id: 1, name: 'Simple Team', description: undefined }),
    ]

    render(
      <Header
        currentView="chat"
        currentConversation={createMockConversation()}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={teamsWithoutDesc}
      />
    )

    // Open dropdown
    fireEvent.click(screen.getByText('Select Team'))

    expect(screen.getByText('Simple Team')).toBeInTheDocument()
    // Description should not be rendered
    expect(screen.queryByText('For research tasks')).not.toBeInTheDocument()
  })

  it('applies correct CSS classes for accessibility', () => {
    render(
      <Header
        currentView="chat"
        currentConversation={createMockConversation()}
        currentTeam={null}
        onTeamSelect={mockOnTeamSelect}
        teams={mockTeams}
      />
    )

    const button = screen.getByText('Select Team')
    expect(button).toHaveClass('focus:outline-none', 'focus:ring-2', 'focus:ring-offset-2', 'focus:ring-blue-500')
  })
})