import { useAssistant } from '../store.jsx'

function fmt(ts) {
  try {
    return new Date(ts).toLocaleTimeString('it-IT', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

export default function Timeline() {
  const { patient } = useAssistant()
  const entries = [...patient.timeline].reverse()

  return (
    <div className="card">
      <h3 className="card-title">Cronologia del percorso</h3>
      <ul className="timeline">
        {entries.map((e, i) => (
          <li key={i} className={`tl-item tl-${e.actor}`}>
            <span className="tl-time">{fmt(e.at)}</span>
            <div className="tl-body">
              <strong>{e.label}</strong>
              {e.detail && <p>{e.detail}</p>}
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}
