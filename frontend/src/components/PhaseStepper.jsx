import { PHASES, phaseIndex } from '../constants.js'
import { useAssistant } from '../store.jsx'

export default function PhaseStepper() {
  const { patient } = useAssistant()
  const current = phaseIndex(patient?.phase)

  return (
    <nav className="stepper">
      {PHASES.map((p, i) => {
        const state = i < current ? 'done' : i === current ? 'active' : 'todo'
        return (
          <div key={p.id} className={`step step-${state}`}>
            <span className="step-dot">{i < current ? '✓' : i + 1}</span>
            <span className="step-label">{p.short}</span>
          </div>
        )
      })}
    </nav>
  )
}
