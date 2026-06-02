const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const MOCK_TOKEN = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMTExMTExMS0xMTExLTExMTEtMTExMS0xMTExMTExMTExMWEiLCJ0ZW5hbnRfaWQiOiIyMjIyMjIyMi0yMjIyLTIyMjItMjIyMi0yMjIyMjIyMjIyMmIiLCJyb2xlIjoic3VwZXJfYWRtaW4iLCJleHAiOjE3ODA0OTQ1MTksImlhdCI6MTc4MDQwODExOX0.isPW5tR2YJyCroWQBUA5w7yx1o7Kegk2d5PfU8Yu7WU'

export async function fetchJson(path: string) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Authorization': `Bearer ${MOCK_TOKEN}`
    }
  })
  if (!response.ok) {
    const body = await response.text()
    throw new Error(`Request failed: ${response.status} ${body}`)
  }
  return await response.json()
}

export async function postJson(path: string, body: Record<string, unknown>) {
  const response = await fetch(`${API_BASE}${path}`, {
    method: 'POST',
    headers: { 
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${MOCK_TOKEN}`
    },
    body: JSON.stringify(body),
  })
  if (!response.ok) {
    const text = await response.text()
    throw new Error(`Request failed: ${response.status} ${text}`)
  }
  return await response.json()
}

