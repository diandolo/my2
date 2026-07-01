import { EVENTS } from '../constants.js'
import { ROLES, useAssistant } from '../store.jsx'

export default function EventControls() {
  const { triggerEvent, loading, role } = useAssistant()

  return (
    <div className="card">
      <h3 className="card-title">Simulazione eventi clinici</h3>
      <p className="card-hint">
        Genera i trigger applicativi/clinici della demo. Ogni evento aggiorna la
        cartella e attiva il supporto proattivo dell'assistente.
      </p>
      <div className="event-buttons">
        {EVENTS.map((e) => (
          <button
            key={e.id}
            className="event-btn"
            disabled={loading}
            onClick={() => triggerEvent(e.id)}
          >
            <span>{e.label}</span>
            {e.role !== 'any' && (
              <span className={`event-role ${e.role === role ? 'me' : ''}`}>
                {ROLES[e.role].short}
              </span>
            )}
          </button>
        ))}
      </div>
    </div>
  )
}
