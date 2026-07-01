import { useEffect, useRef, useState } from 'react'
import { api } from '../api.js'
import { useAssistant } from '../store.jsx'

export default function ChatPanel() {
  const { role, chatSeed, setChatSeed } = useAssistant()
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const endRef = useRef(null)

  // When "Approfondisci" is clicked on a suggestion, seed the input.
  useEffect(() => {
    if (chatSeed) {
      setInput(chatSeed)
      setChatSeed(null)
    }
  }, [chatSeed, setChatSeed])

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const send = async () => {
    const q = input.trim()
    if (!q || busy) return
    const history = messages.map((m) => ({ role: m.role, content: m.content }))
    setMessages((m) => [...m, { role: 'user', content: q }])
    setInput('')
    setBusy(true)
    try {
      const res = await api.chat({ question: q, user_role: role, history })
      setMessages((m) => [
        ...m,
        { role: 'assistant', content: res.answer, sources: res.sources, mode: res.mode },
      ])
    } catch (e) {
      setMessages((m) => [...m, { role: 'assistant', content: `Errore: ${e.message}` }])
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="card chat-card">
      <h3 className="card-title">Assistente conversazionale</h3>
      <p className="card-hint">Interroga l'assistente sul caso paziente corrente.</p>
      <div className="chat-messages">
        {messages.length === 0 && (
          <p className="empty">
            Es.: «Perché è consigliato valutare la sepsi?» oppure «Quali esami
            considerare per questo paziente?»
          </p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`msg msg-${m.role}`}>
            <div className="msg-body">{m.content}</div>
            {m.sources?.length > 0 && (
              <div className="msg-sources">
                Fonti: {m.sources.map((s) => s.title).join(' · ')}
              </div>
            )}
          </div>
        ))}
        {busy && <div className="msg msg-assistant"><em>L'assistente sta scrivendo…</em></div>}
        <div ref={endRef} />
      </div>
      <div className="chat-input">
        <textarea
          rows={2}
          value={input}
          placeholder="Scrivi una domanda…"
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() }
          }}
        />
        <button className="btn btn-primary" onClick={send} disabled={busy}>Invia</button>
      </div>
    </div>
  )
}
