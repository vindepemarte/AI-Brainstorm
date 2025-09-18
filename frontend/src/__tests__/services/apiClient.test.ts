import { ApiClient } from '../../services/apiClient'

// Mock fetch globally
global.fetch = jest.fn()
const mockFetch = fetch as jest.MockedFunction<typeof fetch>

describe('ApiClient Basic Tests', () => {
  let apiClient: ApiClient

  beforeEach(() => {
    apiClient = new ApiClient('http://localhost:8000/api/v1')
    jest.clearAllMocks()
  })

  describe('Basic API Functionality', () => {
    it('creates API client with correct base URL', () => {
      expect(apiClient).toBeInstanceOf(ApiClient)
    })

    it('makes GET request for teams', async () => {
      const mockTeam = { id: 1, name: 'Test Team', created_at: '2024-01-01T00:00:00Z', updated_at: '2024-01-01T00:00:00Z' }
      
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => [mockTeam],
      } as Response)

      const result = await apiClient.getTeams()
      
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/v1/teams/',
        expect.objectContaining({
          headers: { 'Content-Type': 'application/json' }
        })
      )
      expect(result).toEqual([mockTeam])
    })

    it('makes POST request for creating team', async () => {
      const newTeam = { name: 'New Team', description: 'Test team' }
      const createdTeam = { id: 1, ...newTeam, created_at: '2024-01-01T00:00:00Z', updated_at: '2024-01-01T00:00:00Z' }
      
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => createdTeam,
      } as Response)

      const result = await apiClient.createTeam(newTeam)
      
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/v1/teams/',
        expect.objectContaining({
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(newTeam)
        })
      )
      expect(result.name).toBe(newTeam.name)
    })

    it('handles 404 errors', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 404,
        statusText: 'Not Found',
        json: async () => ({ detail: 'Team not found' }),
      } as Response)

      try {
        await apiClient.getTeam(999)
        fail('Expected error to be thrown')
      } catch (error) {
        expect(error).toBeDefined()
        expect((error as any).message).toBe('Team not found')
      }
    })
  })
})