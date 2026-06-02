import { describe, it, expect, beforeEach, vi } from 'vitest'
import { fetchJson, postJson } from '../lib/api'

describe('API utilities', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('fetchJson', () => {
    it('fetches and parses JSON', async () => {
      const mockData = { success: true, data: { id: 1 } }
      global.fetch = vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => mockData,
      })

      const result = await fetchJson('/api/test')
      expect(result).toEqual(mockData)
      expect(global.fetch).toHaveBeenCalledWith(expect.stringContaining('/api/test'))
    })

    it('throws error on non-200 response', async () => {
      global.fetch = vi.fn().mockResolvedValueOnce({
        ok: false,
        status: 404,
        statusText: 'Not Found',
      })

      await expect(fetchJson('/api/missing')).rejects.toThrow()
    })

    it('throws error on fetch failure', async () => {
      global.fetch = vi.fn().mockRejectedValueOnce(new Error('Network error'))

      await expect(fetchJson('/api/test')).rejects.toThrow()
    })
  })

  describe('postJson', () => {
    it('posts and parses JSON', async () => {
      const payload = { name: 'Test' }
      const mockResponse = { id: 1, ...payload }
      global.fetch = vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => mockResponse,
      })

      const result = await postJson('/api/test', payload)
      expect(result).toEqual(mockResponse)
      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/test'),
        expect.objectContaining({
          method: 'POST',
          headers: expect.objectContaining({ 'Content-Type': 'application/json' }),
          body: JSON.stringify(payload),
        })
      )
    })

    it('throws error on non-200 response', async () => {
      global.fetch = vi.fn().mockResolvedValueOnce({
        ok: false,
        status: 400,
        statusText: 'Bad Request',
      })

      await expect(postJson('/api/test', {})).rejects.toThrow()
    })
  })
})
