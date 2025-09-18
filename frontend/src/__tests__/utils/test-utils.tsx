import React from 'react'
import { render, RenderOptions } from '@testing-library/react'

// Test data factories
export const createMockTeam = (overrides = {}) => ({
  id: '1',
  name: 'Test Team',
  description: 'A test team',
  agents: [],
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
  ...overrides,
})

export const createMockAgent = (overrides = {}) => ({
  id: '1',
  name: 'Test Agent',
  role: 'responder',
  system_prompt: 'You are a helpful assistant',
  model: 'gpt-4',
  temperature: 0.7,
  max_tokens: 2000,
  team_id: '1',
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
  ...overrides,
})

export const createMockConversation = (overrides = {}) => ({
  id: '1',
  title: 'Test Conversation',
  user_message: 'Hello, world!',
  final_response: 'Hello back!',
  team_id: '1',
  team: createMockTeam(),
  status: 'completed',
  token_count: 100,
  cost: 0.002,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
  messages: [],
  ...overrides,
})

// Custom render function
interface CustomRenderOptions extends Omit<RenderOptions, 'wrapper'> {
  // Add any custom options here
}

const customRender = (ui: React.ReactElement, options?: CustomRenderOptions) => {
  return render(ui, {
    // Add any providers here if needed
    ...options,
  })
}

// Re-export everything from testing-library
export * from '@testing-library/react'
export { customRender as render }

// Test to satisfy Jest requirements
describe('Test Utils', () => {
  it('should create mock data correctly', () => {
    const team = createMockTeam({ name: 'Custom Team' })
    expect(team.name).toBe('Custom Team')
    expect(team.id).toBe('1')
  })
})