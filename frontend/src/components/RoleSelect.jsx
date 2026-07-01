import { ROLES, useAssistant } from '../store.jsx'

export default function RoleSelect() {
  const { chooseRole, loading } = useAssistant()

  return (
    <div className="role-select">
      <div className="role-card">
        <h1>Assistente Digitale al Percorso Clinico</h1>
        <p className="subtitle">Pronto Soccorso · Proof of Concept</p>
        <p className="role-intro">
          Seleziona il profilo con cui accedere. Le informazioni e i suggerimenti
          mostrati sono personalizzati in base al ruolo.
        </p>
        <div className="role-buttons">
          {Object.values(ROLES).map((r) => (
            <button
              key={r.id}
              className="role-button"
              disabled={loading}
              onClick={() => chooseRole(r.id)}
            >
              <span className="role-icon">{r.id === 'nurse' ? '🩺' : '👨‍⚕️'}</span>
              <span className="role-label">{r.label}</span>
            </button>
          ))}
        </div>
        <p className="disclaimer">
          Il sistema non assegna diagnosi, codici colore o decisioni terapeutiche.
          Propone elementi da valutare; la decisione finale resta sempre
          all'operatore sanitario.
        </p>
      </div>
    </div>
  )
}
