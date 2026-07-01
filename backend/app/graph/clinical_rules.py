"""Deterministic clinical rules.

These functions produce the *mock* (offline) suggestions and chat answers, and
also define the canonical structure that the LLM is asked to fill in. Keeping
the rules here means the demo is clinically coherent even without Azure OpenAI.

None of this output is a decision: every suggestion is framed as an element to
be evaluated by the operator ("valutare", "considerare"), per the requirement
that the system never assigns diagnoses, colour codes or therapy autonomously.
"""
from __future__ import annotations

import uuid

from app.data.knowledge import as_source, get_document, retrieve
from app.graph.context import retrieval_query
from app.models import (
    DocumentSource,
    Patient,
    Phase,
    Severity,
    Suggestion,
)


def _sid() -> str:
    return f"sug-{uuid.uuid4().hex[:8]}"


def _sources(*doc_ids: str) -> list[DocumentSource]:
    out: list[DocumentSource] = []
    for did in doc_ids:
        doc = get_document(did)
        if doc:
            out.append(as_source(doc))
    return out


def deterministic_suggestions(patient: Patient) -> list[Suggestion]:
    """Rule-based suggestions for the patient's current phase."""
    phase = patient.phase
    if phase == Phase.TRIAGE:
        return _triage_suggestions(patient)
    if phase == Phase.MEDICAL_TAKE_CHARGE:
        return _take_charge_suggestions(patient)
    if phase == Phase.RESULTS_REASSESSMENT:
        return _reassessment_suggestions(patient)
    if phase == Phase.CARE_PATHWAY:
        return _care_pathway_suggestions(patient)
    return []


def _triage_suggestions(patient: Patient) -> list[Suggestion]:
    return [
        Suggestion(
            id=_sid(),
            phase=Phase.TRIAGE,
            type="priority_code",
            title="Valutare un codice di priorità elevato (es. codice giallo)",
            detail=(
                "Il quadro può essere compatibile con una patologia infettiva "
                "potenzialmente evolutiva: febbre elevata, tachicardia e "
                "pressione borderline in paziente fragile con comorbidità. Si "
                "suggerisce di valutare un codice di priorità coerente con il "
                "Manuale di Triage e con i protocolli aziendali. La decisione "
                "resta all'operatore."
            ),
            severity=Severity.WARNING,
            sources=_sources("triage-manual", "sepsis-screening"),
        )
    ]


def _take_charge_suggestions(patient: Patient) -> list[Suggestion]:
    return [
        Suggestion(
            id=_sid(),
            phase=Phase.MEDICAL_TAKE_CHARGE,
            type="diagnostic_exam",
            title="Considerare esami ematochimici di primo livello",
            detail=(
                "Nel sospetto di focus infettivo valutare emocromo con formula, "
                "indici di flogosi (PCR, procalcitonina), funzionalità renale "
                "ed elettroliti e lattato per stratificare la gravità."
            ),
            severity=Severity.INFO,
            sources=_sources("infective-workup"),
        ),
        Suggestion(
            id=_sid(),
            phase=Phase.MEDICAL_TAKE_CHARGE,
            type="diagnostic_exam",
            title="Considerare esame urine e urinocoltura",
            detail=(
                "Il dolore addominale/lombare con febbre orienta anche verso un "
                "possibile focolaio urinario: valutare esame urine con "
                "urinocoltura per identificare la sede dell'infezione."
            ),
            severity=Severity.INFO,
            sources=_sources("infective-workup"),
        ),
        Suggestion(
            id=_sid(),
            phase=Phase.MEDICAL_TAKE_CHARGE,
            type="diagnostic_exam",
            title="Considerare emocolture prima dell'eventuale antibiotico",
            detail=(
                "In caso di sospetta infezione sistemica valutare l'esecuzione "
                "di emocolture prima dell'avvio di un'eventuale "
                "antibioticoterapia empirica, secondo bundle."
            ),
            severity=Severity.INFO,
            sources=_sources("sepsis-bundle", "infective-workup"),
        ),
    ]


def _reassessment_suggestions(patient: Patient) -> list[Suggestion]:
    return [
        Suggestion(
            id=_sid(),
            phase=Phase.RESULTS_REASSESSMENT,
            type="reassessment_alert",
            title="Alert: possibile quadro di infezione severa/sepsi – rivalutare",
            detail=(
                "I nuovi dati (indici di flogosi molto elevati, lattato "
                "aumentato, peggioramento dei parametri vitali con ipotensione "
                "e tachipnea) possono essere compatibili con sospetta infezione "
                "severa/sepsi. Si suggerisce di valutare: rivalutazione della "
                "priorità assistenziale, completamento degli accertamenti "
                "mancanti, verifica dell'attivazione del protocollo aziendale e "
                "monitoraggio ravvicinato del paziente."
            ),
            severity=Severity.CRITICAL,
            sources=_sources("sepsis-screening", "reassessment-protocol"),
        )
    ]


def _care_pathway_suggestions(patient: Patient) -> list[Suggestion]:
    return [
        Suggestion(
            id=_sid(),
            phase=Phase.CARE_PATHWAY,
            type="care_pathway",
            title="Valutare attivazione del percorso aziendale sepsi",
            detail=(
                "Il quadro complessivo risulta compatibile con sospetta "
                "sepsi/infezione severa. Elementi da valutare: attivazione del "
                "percorso aziendale dedicato, monitoraggio ravvicinato, terapia "
                "secondo protocollo strutturato (fluidi, antibiotico empirico), "
                "consulenza specialistica, e destinazione (OBI vs ricovero) in "
                "base alla risposta clinica."
            ),
            severity=Severity.CRITICAL,
            sources=_sources("sepsis-bundle", "disposition-obi"),
        )
    ]


# --------------------------------------------------------------------------- #
# Closure checklist (phase 5)
# --------------------------------------------------------------------------- #
def closure_checklist(patient: Patient) -> list[dict]:
    latest = patient.vitals_history[-1] if patient.vitals_history else patient.triage.vitals
    labs_summary = ", ".join(f"{l.name} {l.value}{l.unit}" for l in patient.labs[:4])
    return [
        {"label": "Diagnosi o sospetto diagnostico",
         "value": "Sospetta sepsi / infezione severa (da confermare)",
         "complete": bool(patient.labs)},
        {"label": "Parametri vitali aggiornati",
         "value": f"T {latest.temperature_c}°C, FC {latest.heart_rate_bpm}, "
                  f"PA {latest.systolic_bp_mmhg}/{latest.diastolic_bp_mmhg}",
         "complete": True},
        {"label": "Principali esiti degli esami",
         "value": labs_summary or "In attesa",
         "complete": bool(patient.labs)},
        {"label": "Terapia somministrata",
         "value": ", ".join(patient.therapies) or "Da documentare",
         "complete": bool(patient.therapies)},
        {"label": "Risposta clinica", "value": "Da rivalutare", "complete": False},
        {"label": "Consulenze richieste o effettuate",
         "value": ", ".join(patient.consults) or "Nessuna documentata",
         "complete": bool(patient.consults)},
        {"label": "Motivazione della destinazione finale",
         "value": patient.final_destination or "Da definire",
         "complete": bool(patient.final_destination)},
        {"label": "Indicazioni per follow-up", "value": "Da compilare", "complete": False},
        {"label": "Segnali di allarme comunicati al paziente (se dimissione)",
         "value": "Da compilare", "complete": False},
    ]


# --------------------------------------------------------------------------- #
# Conversational fallback answer
# --------------------------------------------------------------------------- #
def deterministic_answer(patient: Patient, question: str) -> tuple[str, list[DocumentSource]]:
    docs = retrieve(retrieval_query(patient, question), limit=2)
    sources = [as_source(d) for d in docs]
    reference_text = " ".join(d.content for d in docs)
    answer = (
        "In modalità offline (senza Azure OpenAI) l'assistente fornisce una "
        "risposta basata sulla documentazione validata di riferimento.\n\n"
        f"Domanda: «{question}».\n\n"
        f"Sintesi dalle fonti disponibili: {reference_text}\n\n"
        "Nota: si tratta di elementi di supporto da valutare; la decisione "
        "clinica resta in capo all'operatore sanitario."
    )
    return answer, sources
