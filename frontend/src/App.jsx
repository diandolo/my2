import { useAssistant } from './store.jsx'
import RoleSelect from './components/RoleSelect.jsx'
import Header from './components/Header.jsx'
import PhaseStepper from './components/PhaseStepper.jsx'
import PatientPanel from './components/PatientPanel.jsx'
import SuggestionList from './components/SuggestionList.jsx'
import EventControls from './components/EventControls.jsx'
import TriageForm from './components/TriageForm.jsx'
import Checklist from './components/Checklist.jsx'
import Timeline from './components/Timeline.jsx'
import ChatPanel from './components/ChatPanel.jsx'

export default function App() {
  const { role, patient, error } = useAssistant()

  if (!role) return <RoleSelect />
  if (!patient) return <div className="loading-screen">Caricamento paziente…</div>

  return (
    <div className="app">
      <Header />
      <PhaseStepper />
      {error && <div className="banner banner-error">Errore: {error}</div>}

      <main className="layout">
        <section className="col col-left">
          <PatientPanel />
          <Timeline />
        </section>

        <section className="col col-center">
          {role === 'nurse' && <TriageForm />}
          <SuggestionList />
          {patient.phase === 'closure' && <Checklist />}
        </section>

        <section className="col col-right">
          <EventControls />
          <ChatPanel />
        </section>
      </main>
    </div>
  )
}
