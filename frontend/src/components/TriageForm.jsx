import { useState } from 'react'
import { useAssistant } from '../store.jsx'

const PRIORITY_CODES = ['Bianco', 'Verde', 'Azzurro', 'Giallo', 'Rosso']

export default function TriageForm() {
  const { patient, submitTriage, confirmPriority, loading } = useAssistant()
  const t = patient.triage
  const v = t.vitals || {}
  const [form, setForm] = useState({
    access_reason: t.access_reason,
    symptoms: t.symptoms.join(', '),
    anamnesis: t.anamnesis,
    comorbidities: t.comorbidities.join(', '),
    frailty: t.frailty,
    temperature_c: v.temperature_c ?? '',
    heart_rate_bpm: v.heart_rate_bpm ?? '',
    systolic_bp_mmhg: v.systolic_bp_mmhg ?? '',
    diastolic_bp_mmhg: v.diastolic_bp_mmhg ?? '',
    respiratory_rate: v.respiratory_rate ?? '',
    spo2_percent: v.spo2_percent ?? '',
  })

  const upd = (k) => (e) =>
    setForm({ ...form, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })

  const onSubmit = (e) => {
    e.preventDefault()
    submitTriage({
      access_reason: form.access_reason,
      symptoms: form.symptoms.split(',').map((s) => s.trim()).filter(Boolean),
      anamnesis: form.anamnesis,
      comorbidities: form.comorbidities.split(',').map((s) => s.trim()).filter(Boolean),
      frailty: form.frailty,
      vitals: {
        temperature_c: parseFloat(form.temperature_c) || null,
        heart_rate_bpm: parseInt(form.heart_rate_bpm) || null,
        systolic_bp_mmhg: parseInt(form.systolic_bp_mmhg) || null,
        diastolic_bp_mmhg: parseInt(form.diastolic_bp_mmhg) || null,
        respiratory_rate: parseInt(form.respiratory_rate) || null,
        spo2_percent: parseInt(form.spo2_percent) || null,
      },
    })
  }

  return (
    <div className="card">
      <h3 className="card-title">Scheda di triage (infermiere)</h3>
      <form className="triage-form" onSubmit={onSubmit}>
        <label>Motivo di accesso
          <input value={form.access_reason} onChange={upd('access_reason')} />
        </label>
        <label>Sintomi (separati da virgola)
          <input value={form.symptoms} onChange={upd('symptoms')} />
        </label>
        <label>Anamnesi essenziale
          <textarea rows={2} value={form.anamnesis} onChange={upd('anamnesis')} />
        </label>
        <label>Comorbidità (separate da virgola)
          <input value={form.comorbidities} onChange={upd('comorbidities')} />
        </label>
        <label className="checkbox">
          <input type="checkbox" checked={form.frailty} onChange={upd('frailty')} />
          Paziente fragile
        </label>
        <div className="vitals-inputs">
          <label>T °C<input value={form.temperature_c} onChange={upd('temperature_c')} /></label>
          <label>FC<input value={form.heart_rate_bpm} onChange={upd('heart_rate_bpm')} /></label>
          <label>PA sist.<input value={form.systolic_bp_mmhg} onChange={upd('systolic_bp_mmhg')} /></label>
          <label>PA diast.<input value={form.diastolic_bp_mmhg} onChange={upd('diastolic_bp_mmhg')} /></label>
          <label>FR<input value={form.respiratory_rate} onChange={upd('respiratory_rate')} /></label>
          <label>SpO₂<input value={form.spo2_percent} onChange={upd('spo2_percent')} /></label>
        </div>
        <button className="btn btn-primary" type="submit" disabled={loading}>
          Salva triage e richiedi suggerimenti
        </button>
      </form>

      <div className="priority-confirm">
        <span className="field-k">Conferma codice di priorità (decisione operatore):</span>
        <div className="priority-codes">
          {PRIORITY_CODES.map((c) => (
            <button
              key={c}
              className={`code-btn code-${c.toLowerCase()} ${patient.confirmed_priority_code === c ? 'sel' : ''}`}
              onClick={() => confirmPriority(c)}
            >{c}</button>
          ))}
        </div>
      </div>
    </div>
  )
}
