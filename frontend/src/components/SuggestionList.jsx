import { useAssistant } from '../store.jsx'
import SuggestionCard from './SuggestionCard.jsx'

export default function SuggestionList() {
  const { patient, suggestions, role, loadSuggestions, loading } = useAssistant()

  // Show suggestions for the current phase (proactive support).
  const current = suggestions.filter((s) => s.phase === patient.phase)
  const hasCritical = current.some((s) => s.severity === 'critical' && s.status === 'pending')

  return (
    <div className="card">
      <div className="card-title-row">
        <h3 className="card-title">
          Suggerimenti dell'assistente
          {hasCritical && <span className="pulse-dot" title="Alert attivo" />}
        </h3>
        <button
          className="btn btn-ghost btn-sm"
          onClick={() => loadSuggestions(role)}
          disabled={loading}
        >↻ Rigenera</button>
      </div>

      {hasCritical && (
        <div className="alert-banner">
          ⚠ Alert clinico: rivalutazione consigliata. Apri il dettaglio della motivazione.
        </div>
      )}

      {current.length === 0 ? (
        <p className="empty">Nessun suggerimento attivo per questa fase.</p>
      ) : (
        <div className="suggestion-list">
          {current.map((s) => <SuggestionCard key={s.id} suggestion={s} />)}
        </div>
      )}
    </div>
  )
}
