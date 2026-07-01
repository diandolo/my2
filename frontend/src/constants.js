export const PHASES = [
  { id: 'triage', label: '1. Triage', short: 'Triage' },
  { id: 'medical_take_charge', label: '2. Presa in carico', short: 'Presa in carico' },
  { id: 'results_reassessment', label: '3. Rivalutazione', short: 'Rivalutazione' },
  { id: 'care_pathway', label: '4. Percorso assistenziale', short: 'Percorso' },
  { id: 'closure', label: '5. Chiusura', short: 'Chiusura' },
]

export function phaseIndex(id) {
  return PHASES.findIndex((p) => p.id === id)
}

// Clinical events selectable in the demo control panel, with which role
// typically triggers them.
export const EVENTS = [
  { id: 'triage_completed', label: 'Completa scheda di triage', role: 'nurse' },
  { id: 'take_charge', label: 'Presa in carico medica', role: 'doctor' },
  { id: 'lab_results_available', label: 'Esami ematochimici disponibili', role: 'doctor' },
  { id: 'urine_results_available', label: 'Esame urine disponibile', role: 'doctor' },
  { id: 'vitals_updated', label: 'Aggiornamento parametri vitali', role: 'any' },
  { id: 'clinical_reassessment', label: 'Inserisci rivalutazione clinica', role: 'doctor' },
  { id: 'protocol_decision', label: 'Attiva percorso sepsi', role: 'doctor' },
]

export const SEVERITY_LABEL = {
  info: 'Informativo',
  warning: 'Attenzione',
  critical: 'Critico',
}
