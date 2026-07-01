"""Orchestration between the API, the patient store and the LangGraph agent."""
from __future__ import annotations

from datetime import datetime

from app.data.patient import (
    LAB_RESULTS,
    UPDATED_VITALS,
    URINE_RESULTS,
    store,
)
from app.graph import clinical_rules
from app.graph.clinical_graph import get_compiled_graph
from app.models import (
    ChatMessage,
    ChatResponse,
    ChecklistItem,
    ClinicalEventType,
    Patient,
    Phase,
    Role,
    Suggestion,
    SuggestionStatus,
    SuggestionsResponse,
)


def _run_suggestions(patient: Patient, user_role: Role) -> tuple[list[Suggestion], str]:
    graph = get_compiled_graph()
    result = graph.invoke(
        {"patient": patient, "mode": "proactive", "user_role": user_role.value}
    )
    return result.get("suggestions", []), result.get("response_mode", "mock")


def generate_suggestions(user_role: Role) -> SuggestionsResponse:
    """Proactive support: (re)generate suggestions for the current phase."""
    patient = store.get()
    suggestions, mode = _run_suggestions(patient, user_role)

    # Replace any still-pending suggestions for this phase, keep decided ones.
    kept = [
        s for s in patient.suggestions
        if s.phase != patient.phase or s.status != SuggestionStatus.PENDING
    ]
    patient.suggestions = kept + suggestions
    return SuggestionsResponse(suggestions=suggestions, mode=mode)


def chat(question: str, user_role: Role, history: list[ChatMessage],
         suggestion_id: str | None = None) -> ChatResponse:
    """Conversational support: answer an operator question about the patient."""
    patient = store.get()
    graph = get_compiled_graph()
    result = graph.invoke(
        {
            "patient": patient,
            "mode": "conversational",
            "user_role": user_role.value,
            "question": question,
            "history": [m.model_dump() for m in history],
        }
    )
    return ChatResponse(
        answer=result.get("answer", ""),
        sources=result.get("retrieved_sources", []),
        mode=result.get("response_mode", "mock"),
    )


def apply_suggestion_action(suggestion_id: str, action: str) -> Suggestion | None:
    patient = store.get()
    for s in patient.suggestions:
        if s.id == suggestion_id:
            if action == "accept":
                s.status = SuggestionStatus.ACCEPTED
                store.add_timeline(
                    "Suggerimento accettato", s.title, actor="operator"
                )
            elif action == "ignore":
                s.status = SuggestionStatus.IGNORED
                store.add_timeline(
                    "Suggerimento ignorato", s.title, actor="operator"
                )
            # "deepen" doesn't change status; it opens the conversational mode.
            return s
    return None


def get_checklist() -> list[ChecklistItem]:
    patient = store.get()
    return [ChecklistItem(**item) for item in clinical_rules.closure_checklist(patient)]


# --------------------------------------------------------------------------- #
# Clinical event handling (drives proactive support)
# --------------------------------------------------------------------------- #
def handle_event(event: ClinicalEventType, user_role: Role) -> SuggestionsResponse:
    """Apply a clinical/application trigger, advancing the simulation."""
    patient = store.get()

    if event == ClinicalEventType.TRIAGE_COMPLETED:
        patient.phase = Phase.TRIAGE
        store.add_timeline("Scheda di triage completata",
                           "Salvati sintomi, motivo di accesso e parametri vitali.",
                           actor="nurse")

    elif event == ClinicalEventType.TAKE_CHARGE:
        patient.phase = Phase.MEDICAL_TAKE_CHARGE
        store.add_timeline("Presa in carico medica",
                           "Il medico ha preso in carico il paziente.",
                           actor="doctor")

    elif event == ClinicalEventType.LAB_RESULTS_AVAILABLE:
        patient.labs = list(LAB_RESULTS)
        patient.phase = Phase.RESULTS_REASSESSMENT
        store.add_timeline("Disponibili esami ematochimici",
                           "Emocromo, indici di flogosi, funzionalità renale, lattato.",
                           actor="lab")

    elif event == ClinicalEventType.URINE_RESULTS_AVAILABLE:
        patient.urine = list(URINE_RESULTS)
        patient.phase = Phase.RESULTS_REASSESSMENT
        store.add_timeline("Disponibile esame urine",
                           "Leucociti urinari, nitriti ed esterasi leucocitaria positivi.",
                           actor="lab")

    elif event == ClinicalEventType.VITALS_UPDATED:
        UPDATED_VITALS.recorded_at = datetime.utcnow()
        patient.vitals_history.append(UPDATED_VITALS)
        patient.phase = Phase.RESULTS_REASSESSMENT
        store.add_timeline("Aggiornamento parametri vitali",
                           "Peggioramento: ipotensione, tachicardia e tachipnea.",
                           actor="nurse")

    elif event == ClinicalEventType.CLINICAL_REASSESSMENT:
        patient.phase = Phase.CARE_PATHWAY
        store.add_timeline("Rivalutazione clinica inserita",
                           "Documentata rivalutazione del medico.",
                           actor="doctor")

    elif event == ClinicalEventType.PROTOCOL_DECISION:
        patient.phase = Phase.CLOSURE
        patient.therapies.append("Fluidi ev + antibiotico empirico ad ampio spettro")
        patient.consults.append("Consulenza infettivologica")
        patient.final_destination = "OBI – osservazione ravvicinata"
        store.add_timeline("Attivazione percorso sepsi",
                           "Valutata l'attivazione del percorso aziendale dedicato.",
                           actor="doctor")

    # Regenerate proactive suggestions for the (possibly new) phase.
    return generate_suggestions(user_role)
