import { useAssistant } from '../store.jsx'

function Vital({ label, value, unit, warn }) {
  return (
    <div className={`vital ${warn ? 'vital-warn' : ''}`}>
      <span className="vital-value">{value ?? '—'}<small>{unit}</small></span>
      <span className="vital-label">{label}</span>
    </div>
  )
}

export default function PatientPanel() {
  const { patient } = useAssistant()
  const v = patient.vitals_history[patient.vitals_history.length - 1] || {}

  return (
    <div className="card">
      <h3 className="card-title">Scheda paziente</h3>
      <div className="patient-meta">
        <div><strong>{patient.name}</strong> · {patient.age} anni · {patient.sex}</div>
        {patient.frailty && <span className="tag tag-warn">Paziente fragile</span>}
      </div>
      <div className="field"><span className="field-k">Comorbidità</span>
        <span>{patient.comorbidities.join(', ') || '—'}</span></div>
      <div className="field"><span className="field-k">Motivo di accesso</span>
        <span>{patient.triage.access_reason}</span></div>
      <div className="field"><span className="field-k">Sintomi</span>
        <span>{patient.triage.symptoms.join(', ')}</span></div>

      <h4 className="sub-title">Parametri vitali</h4>
      <div className="vitals-grid">
        <Vital label="Temp." value={v.temperature_c} unit="°C" warn={v.temperature_c >= 38} />
        <Vital label="FC" value={v.heart_rate_bpm} unit="bpm" warn={v.heart_rate_bpm >= 100} />
        <Vital label="PA sist." value={v.systolic_bp_mmhg} unit="mmHg" warn={v.systolic_bp_mmhg < 100} />
        <Vital label="FR" value={v.respiratory_rate} unit="/min" warn={v.respiratory_rate >= 22} />
        <Vital label="SpO₂" value={v.spo2_percent} unit="%" warn={v.spo2_percent < 94} />
      </div>

      {(patient.labs.length > 0 || patient.urine.length > 0) && (
        <>
          <h4 className="sub-title">Esami</h4>
          <table className="labs">
            <tbody>
              {[...patient.labs, ...patient.urine].map((l, i) => (
                <tr key={i} className={`flag-${l.flag}`}>
                  <td>{l.name}</td>
                  <td className="lab-val">{l.value} {l.unit}</td>
                  <td className="lab-ref">{l.reference_range}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  )
}
