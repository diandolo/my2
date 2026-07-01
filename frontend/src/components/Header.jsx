import { ROLES, useAssistant } from '../store.jsx'

export default function Header() {
  const { role, aiMode, patient, reset, loading } = useAssistant()
  const roleInfo = ROLES[role]

  return (
    <header className="header">
      <div className="header-left">
        <span className="logo">＋ Assistente PS</span>
        <span className={`ai-badge ai-${aiMode}`}>
          AI: {aiMode === 'llm' ? 'Azure OpenAI' : 'mock offline'}
        </span>
      </div>
      <div className="header-center">
        {patient && (
          <span className="header-patient">
            {patient.name} · {patient.age} anni · {patient.sex}
            {patient.confirmed_priority_code && (
              <span className={`code-chip code-${patient.confirmed_priority_code.toLowerCase()}`}>
                Codice {patient.confirmed_priority_code}
              </span>
            )}
          </span>
        )}
      </div>
      <div className="header-right">
        <span className="role-pill">{roleInfo?.label}</span>
        <button className="btn btn-ghost" onClick={reset} disabled={loading}>
          ↺ Reset demo
        </button>
      </div>
    </header>
  )
}
