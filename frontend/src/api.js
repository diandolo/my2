// Thin API client for the FastAPI backend.
const BASE = import.meta.env.VITE_API_BASE || ''

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(`API ${res.status}: ${text || res.statusText}`)
  }
  return res.status === 204 ? null : res.json()
}

export const api = {
  health: () => request('/api/health'),
  getPatient: () => request('/api/patient'),
  resetPatient: () => request('/api/patient/reset', { method: 'POST' }),
  submitTriage: (payload) =>
    request('/api/patient/triage', { method: 'POST', body: JSON.stringify(payload) }),
  confirmPriority: (priority_code) =>
    request('/api/patient/confirm-priority', {
      method: 'POST',
      body: JSON.stringify({ priority_code }),
    }),
  getChecklist: () => request('/api/patient/checklist'),

  getSuggestions: (role) =>
    request(`/api/assistant/suggestions?user_role=${role}`, { method: 'POST' }),
  suggestionAction: (id, action) =>
    request(`/api/assistant/suggestions/${id}/action`, {
      method: 'POST',
      body: JSON.stringify({ action }),
    }),
  chat: (payload) =>
    request('/api/assistant/chat', { method: 'POST', body: JSON.stringify(payload) }),

  triggerEvent: (event, role) =>
    request(`/api/events?user_role=${role}`, {
      method: 'POST',
      body: JSON.stringify({ event }),
    }),
}
