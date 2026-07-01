"""Patient-facing endpoints."""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter

from app.data.patient import store
from app.models import (
    ChecklistItem,
    ConfirmPriorityRequest,
    Patient,
    Phase,
    TriageSubmission,
)
from app.services import assistant

router = APIRouter(prefix="/api/patient", tags=["patient"])


@router.get("", response_model=Patient)
def get_patient() -> Patient:
    return store.get()


@router.post("/reset", response_model=Patient)
def reset_patient() -> Patient:
    return store.reset()


@router.post("/triage", response_model=Patient)
def submit_triage(payload: TriageSubmission) -> Patient:
    """Nurse submits/updates triage data (trigger: triage completion)."""
    patient = store.get()
    vitals = payload.vitals
    vitals.recorded_at = vitals.recorded_at or datetime.utcnow()
    patient.triage.access_reason = payload.access_reason
    patient.triage.symptoms = payload.symptoms
    patient.triage.anamnesis = payload.anamnesis
    patient.triage.comorbidities = payload.comorbidities
    patient.triage.frailty = payload.frailty
    patient.triage.vitals = vitals
    patient.triage.proposed_priority_code = payload.proposed_priority_code
    patient.comorbidities = payload.comorbidities or patient.comorbidities
    patient.frailty = payload.frailty
    patient.vitals_history.append(vitals)
    patient.phase = Phase.TRIAGE
    store.add_timeline("Scheda di triage salvata",
                       f"Motivo: {payload.access_reason}", actor="nurse")
    return patient


@router.post("/confirm-priority", response_model=Patient)
def confirm_priority(payload: ConfirmPriorityRequest) -> Patient:
    """The operator confirms the priority code (the system never assigns it)."""
    patient = store.get()
    patient.confirmed_priority_code = payload.priority_code
    patient.triage.proposed_priority_code = payload.priority_code
    store.add_timeline("Codice di priorità confermato dall'operatore",
                       payload.priority_code, actor="operator")
    return patient


@router.get("/checklist", response_model=list[ChecklistItem])
def checklist() -> list[ChecklistItem]:
    return assistant.get_checklist()
