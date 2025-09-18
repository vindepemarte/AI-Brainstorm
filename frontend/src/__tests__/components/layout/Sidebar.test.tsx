import React from 'react'
import { screen, fireEvent } from '@testing-library/react'
import { render, createMockConversation } from '../../utils/test-utils'
import Sidebar from '../../../components/layout/Sidebar'

describe('Sidebar Component', () => {
  const mockOnViewChange = jest.fn()
  const mockOnConversationSelect = jest.fn()
  const mockOnNewConversation = jest.fn()
  
  const mockConversations = [
    createMockConversation({ 
      id: 1, 
      title: 'First Conversation', 
      updated_at: '2024-01-01T10:00:00Z' 
    }),
    createMockConversation({ 
      id: 2, 
      title: 'Second Conversation', 
      updated_at: '2024-01-02T15:30:00Z' 
    }),
  ]

  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders the sidebar header', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={[]}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    expect(screen.getByText('AI Collaboration')).toBeInTheDocument()
    expect(screen.getByText('New Chat')).toBeInTheDocument()
  })

  it('renders navigation menu items', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={[]}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    expect(screen.getByText('Chat')).toBeInTheDocument()
    expect(screen.getByText('Teams')).toBeInTheDocument()
    expect(screen.getByText('History')).toBeInTheDocument()
  })

  it('highlights the current view', () => {
    render(
      <Sidebar
        currentView="teams"
        onViewChange={mockOnViewChange}
        conversations={[]}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    const teamsButton = screen.getByText('Teams').closest('button')
    expect(teamsButton).toHaveClass('bg-blue-100', 'text-blue-700')

    const chatButton = screen.getByText('Chat').closest('button')
    expect(chatButton).toHaveClass('text-gray-600')
  })

  it('calls onViewChange when navigation item is clicked', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={[]}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    fireEvent.click(screen.getByText('Teams'))
    expect(mockOnViewChange).toHaveBeenCalledWith('teams')

    fireEvent.click(screen.getByText('History'))
    expect(mockOnViewChange).toHaveBeenCalledWith('history')
  })

  it('calls onNewConversation when New Chat button is clicked', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={[]}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    fireEvent.click(screen.getByText('New Chat'))
    expect(mockOnNewConversation).toHaveBeenCalled()
  })

  it('displays recent conversations when in chat view', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={mockConversations}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    expect(screen.getByText('Recent')).toBeInTheDocument()
    expect(screen.getByText('First Conversation')).toBeInTheDocument()
    expect(screen.getByText('Second Conversation')).toBeInTheDocument()
  })

  it('does not display recent conversations when not in chat view', () => {
    render(
      <Sidebar
        currentView="teams"
        onViewChange={mockOnViewChange}
        conversations={mockConversations}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    expect(screen.queryByText('Recent')).not.toBeInTheDocument()
    expect(screen.queryByText('First Conversation')).not.toBeInTheDocument()
  })

  it('does not display recent conversations when conversations array is empty', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={[]}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    expect(screen.queryByText('Recent')).not.toBeInTheDocument()
  })

  it('displays conversation dates', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={mockConversations}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    // Check if dates are formatted and displayed
    expect(screen.getByText('1/1/2024')).toBeInTheDocument()
    expect(screen.getByText('1/2/2024')).toBeInTheDocument()
  })

  it('highlights the current conversation', () => {
    const currentConversation = mockConversations[0]
    
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={mockConversations}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={currentConversation}
      />
    )

    const currentConvButton = screen.getByText('First Conversation').closest('button')
    const otherConvButton = screen.getByText('Second Conversation').closest('button')

    expect(currentConvButton).toHaveClass('bg-gray-100', 'text-gray-900')
    expect(otherConvButton).toHaveClass('text-gray-600')
  })

  it('calls onConversationSelect when conversation is clicked', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={mockConversations}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    fireEvent.click(screen.getByText('First Conversation'))
    expect(mockOnConversationSelect).toHaveBeenCalledWith(mockConversations[0])

    fireEvent.click(screen.getByText('Second Conversation'))
    expect(mockOnConversationSelect).toHaveBeenCalledWith(mockConversations[1])
  })

  it('truncates long conversation titles', () => {
    const longTitleConversation = createMockConversation({
      id: 3,
      title: 'This is a very long conversation title that should be truncated',
      updated_at: '2024-01-03T12:00:00Z'
    })

    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={[longTitleConversation]}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    const titleElement = screen.getByText('This is a very long conversation title that should be truncated')
    expect(titleElement).toHaveClass('truncate')
  })

  it('applies hover effects to navigation items', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={[]}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    const teamsButton = screen.getByText('Teams').closest('button')
    expect(teamsButton).toHaveClass('hover:bg-gray-50', 'hover:text-gray-900')
  })

  it('applies focus styles for accessibility', () => {
    render(
      <Sidebar
        currentView="chat"
        onViewChange={mockOnViewChange}
        conversations={[]}
        onConversationSelect={mockOnConversationSelect}
        onNewConversation={mockOnNewConversation}
        currentConversation={null}
      />
    )

    const newChatButton = screen.getByText('New Chat').closest('button')
    expect(newChatButton).toHaveClass('focus:outline-none', 'focus:ring-2', 'focus:ring-offset-2', 'focus:ring-blue-500')
  })
})