import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api } from './api.js'

const AssistantContext = createContext(null)

export const ROLES = {
  nurse: { id: 'nurse', label: 'Infermiere di triage', short: 'Infermiere' },
  doctor: { id: 'doctor', label: 'Medico di Pronto Soccorso', short: 'Medico' },
}

export function AssistantProvider({ children }) {
  const [role, setRole] = useState(null)
  const [patient, setPatient] = useState(null)
  const [suggestions, setSuggestions] = useState([])
  const [aiMode, setAiMode] = useState('mock')
  const [checklist, setChecklist] = useState([])
  const [chatOpen, setChatOpen] = useState(false)
  const [chatSeed, setChatSeed] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const refreshPatient = useCallback(async () => {
    const p = await api.getPatient()
    setPatient(p)
    setSuggestions(p.suggestions || [])
    return p
  }, [])

  const loadSuggestions = useCallback(async (r) => {
    const res = await api.getSuggestions(r)
    setAiMode(res.mode)
    await refreshPatient()
    return res
  }, [refreshPatient])

  // On role selection, load health + patient + suggestions.
  const chooseRole = useCallback(async (r) => {
    setLoading(true)
    setError(null)
    try {
      const h = await api.health()
      setAiMode(h.ai_mode)
      setRole(r)
      await refreshPatient()
      await loadSuggestions(r)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [refreshPatient, loadSuggestions])

  const triggerEvent = useCallback(async (event) => {
    setLoading(true)
    setError(null)
    try {
      const res = await api.triggerEvent(event, role)
      setAiMode(res.mode)
      await refreshPatient()
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [role, refreshPatient])

  const actOnSuggestion = useCallback(async (id, action) => {
    if (action === 'deepen') {
      const s = suggestions.find((x) => x.id === id)
      setChatSeed(s ? `Approfondisci il suggerimento: "${s.title}"` : null)
      setChatOpen(true)
      return
    }
    await api.suggestionAction(id, action)
    await refreshPatient()
  }, [suggestions, refreshPatient])

  const submitTriage = useCallback(async (payload) => {
    setLoading(true)
    try {
      await api.submitTriage(payload)
      await loadSuggestions(role)
    } finally {
      setLoading(false)
    }
  }, [role, loadSuggestions])

  const confirmPriority = useCallback(async (code) => {
    await api.confirmPriority(code)
    await refreshPatient()
  }, [refreshPatient])

  const reset = useCallback(async () => {
    setLoading(true)
    try {
      await api.resetPatient()
      await refreshPatient()
      if (role) await loadSuggestions(role)
      setChecklist([])
    } finally {
      setLoading(false)
    }
  }, [role, refreshPatient, loadSuggestions])

  const loadChecklist = useCallback(async () => {
    const c = await api.getChecklist()
    setChecklist(c)
  }, [])

  // Refresh checklist automatically when reaching closure phase.
  useEffect(() => {
    if (patient?.phase === 'closure') loadChecklist()
  }, [patient?.phase, loadChecklist])

  const value = {
    role, patient, suggestions, aiMode, checklist,
    chatOpen, chatSeed, loading, error,
    setChatOpen, setChatSeed,
    chooseRole, refreshPatient, loadSuggestions, triggerEvent,
    actOnSuggestion, submitTriage, confirmPriority, reset, loadChecklist,
  }

  return <AssistantContext.Provider value={value}>{children}</AssistantContext.Provider>
}

export function useAssistant() {
  const ctx = useContext(AssistantContext)
  if (!ctx) throw new Error('useAssistant must be used within AssistantProvider')
  return ctx
}
