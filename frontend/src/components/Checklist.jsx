import { useAssistant } from '../store.jsx'

export default function Checklist() {
  const { checklist, patient } = useAssistant()

  return (
    <div className="card">
      <h3 className="card-title">Checklist finale di chiusura</h3>
      <p className="card-hint">
        Verifica di completezza prima di dimissione, trasferimento in OBI o
        ricovero. Gli elementi mancanti restano da compilare a cura dell'operatore.
      </p>
      {patient.final_destination && (
        <div className="destination">Destinazione proposta: <strong>{patient.final_destination}</strong></div>
      )}
      <ul className="checklist">
        {checklist.map((c, i) => (
          <li key={i} className={c.complete ? 'ok' : 'todo'}>
            <span className="check-box">{c.complete ? '✓' : '○'}</span>
            <div>
              <strong>{c.label}</strong>
              <span className="check-val">{c.value}</span>
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}
