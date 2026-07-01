import { SEVERITY_LABEL } from '../constants.js'
import { useAssistant } from '../store.jsx'

export default function SuggestionCard({ suggestion }) {
  const { actOnSuggestion } = useAssistant()
  const s = suggestion
  const decided = s.status !== 'pending'

  return (
    <article className={`suggestion sev-${s.severity} ${decided ? 'decided' : ''}`}>
      <div className="suggestion-head">
        <span className={`sev-badge sev-badge-${s.severity}`}>
          {SEVERITY_LABEL[s.severity]}
        </span>
        {s.status === 'accepted' && <span className="status-chip accepted">Accettato</span>}
        {s.status === 'ignored' && <span className="status-chip ignored">Ignorato</span>}
      </div>
      <h4 className="suggestion-title">{s.title}</h4>
      <p className="suggestion-detail">{s.detail}</p>

      {s.sources.length > 0 && (
        <div className="sources">
          <span className="sources-k">Fonte documentale:</span>
          <ul>
            {s.sources.map((src) => (
              <li key={src.id} title={src.reference}>{src.title}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="suggestion-actions">
        <button
          className="btn btn-accept"
          disabled={decided}
          onClick={() => actOnSuggestion(s.id, 'accept')}
        >✓ Accetta</button>
        <button
          className="btn btn-ignore"
          disabled={decided}
          onClick={() => actOnSuggestion(s.id, 'ignore')}
        >✕ Ignora</button>
        <button
          className="btn btn-deepen"
          onClick={() => actOnSuggestion(s.id, 'deepen')}
        >💬 Approfondisci</button>
      </div>
    </article>
  )
}
