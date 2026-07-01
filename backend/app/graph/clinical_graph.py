"""The LangGraph clinical-assistant agent.

The graph has two entry paths selected by a router:

    retrieve ─► (route) ─► generate_suggestions   (proactive support)
                        └► answer_question         (conversational support)

`retrieve` grounds every response in the validated knowledge base; the two
leaf nodes call Azure OpenAI when available and otherwise fall back to the
deterministic clinical rules.
"""
from __future__ import annotations

import json
from typing import Any, Literal, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from app.data.knowledge import as_source, get_document, retrieve
from app.graph import clinical_rules
from app.graph.context import patient_summary, retrieval_query
from app.graph.llm import invoke_json, invoke_text, llm_available
from app.models import (
    DocumentSource,
    Patient,
    Phase,
    Severity,
    Suggestion,
    SuggestionStatus,
)


class AgentState(TypedDict, total=False):
    patient: Patient
    mode: Literal["proactive", "conversational"]
    user_role: str
    question: str
    history: list[dict]
    summary: str
    retrieved: list[dict]          # serialised DocumentSource + content
    suggestions: list[Suggestion]
    answer: str
    retrieved_sources: list[DocumentSource]
    response_mode: Literal["llm", "mock"]


SYSTEM_PROMPT = (
    "Sei un assistente digitale a supporto del percorso clinico in Pronto "
    "Soccorso. NON assegni diagnosi, codici colore o decisioni terapeutiche: "
    "proponi al professionista elementi da valutare, sempre motivati e "
    "riconducibili alla documentazione validata fornita nel contesto. Usa un "
    "linguaggio prudente ('valutare', 'considerare'). La responsabilità della "
    "decisione finale resta all'operatore sanitario. Rispondi in italiano."
)


# --------------------------------------------------------------------------- #
# Nodes
# --------------------------------------------------------------------------- #
def _retrieve_node(state: AgentState) -> dict:
    patient = state["patient"]
    extra = state.get("question", "") if state.get("mode") == "conversational" else ""
    docs = retrieve(retrieval_query(patient, extra), limit=3)
    retrieved = [
        {"id": d.id, "title": d.title, "reference": d.reference, "content": d.content}
        for d in docs
    ]
    return {"summary": patient_summary(patient), "retrieved": retrieved}


def _sources_block(retrieved: list[dict]) -> str:
    return "\n".join(
        f"[{d['id']}] {d['title']} — {d['reference']}\n{d['content']}"
        for d in retrieved
    )


def _generate_suggestions_node(state: AgentState) -> dict:
    patient: Patient = state["patient"]
    fallback = clinical_rules.deterministic_suggestions(patient)

    if not llm_available():
        return {"suggestions": fallback, "response_mode": "mock"}

    retrieved = state.get("retrieved", [])
    allowed_ids = [d["id"] for d in retrieved]
    user_prompt = (
        f"Fase del percorso: {patient.phase.value}.\n"
        f"Profilo operatore: {state.get('user_role')}.\n\n"
        f"CONTESTO CLINICO:\n{state.get('summary')}\n\n"
        f"DOCUMENTAZIONE VALIDATA DISPONIBILE:\n{_sources_block(retrieved)}\n\n"
        "Genera da 1 a 3 suggerimenti pertinenti alla fase corrente. "
        "Restituisci SOLO un oggetto JSON con questa forma:\n"
        '{"suggestions": [{"title": "...", "detail": "motivazione clinica '
        'sintetica", "severity": "info|warning|critical", "source_ids": '
        f'["uno tra {allowed_ids}"]}}]}}. '
        "Ogni suggerimento deve essere un elemento da valutare, non una "
        "decisione."
    )
    data = invoke_json(SYSTEM_PROMPT, user_prompt)
    parsed = _parse_llm_suggestions(data, patient)
    if not parsed:
        return {"suggestions": fallback, "response_mode": "mock"}
    return {"suggestions": parsed, "response_mode": "llm"}


def _answer_node(state: AgentState) -> dict:
    patient: Patient = state["patient"]
    question = state.get("question", "")

    if not llm_available():
        answer, sources = clinical_rules.deterministic_answer(patient, question)
        return {"answer": answer, "retrieved_sources": sources, "response_mode": "mock"}

    retrieved = state.get("retrieved", [])
    history_text = "\n".join(
        f"{m.get('role')}: {m.get('content')}" for m in state.get("history", [])
    )
    user_prompt = (
        f"Profilo operatore: {state.get('user_role')}.\n"
        f"CONTESTO CLINICO PAZIENTE:\n{state.get('summary')}\n\n"
        f"DOCUMENTAZIONE VALIDATA:\n{_sources_block(retrieved)}\n\n"
        f"CONVERSAZIONE PRECEDENTE:\n{history_text or '(nessuna)'}\n\n"
        f"DOMANDA DELL'OPERATORE: {question}\n\n"
        "Rispondi in modo sintetico, motivato e prudente, citando le fonti "
        "pertinenti. Ricorda che la decisione resta all'operatore."
    )
    text = invoke_text(SYSTEM_PROMPT, user_prompt)
    if not text:
        answer, sources = clinical_rules.deterministic_answer(patient, question)
        return {"answer": answer, "retrieved_sources": sources, "response_mode": "mock"}

    sources = [
        as_source(get_document(d["id"]))  # type: ignore[arg-type]
        for d in retrieved
        if get_document(d["id"])
    ]
    return {"answer": text, "retrieved_sources": sources, "response_mode": "llm"}


def _route(state: AgentState) -> str:
    return "converse" if state.get("mode") == "conversational" else "suggest"


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _parse_llm_suggestions(data: Optional[dict], patient: Patient) -> list[Suggestion]:
    if not data or "suggestions" not in data:
        return []
    out: list[Suggestion] = []
    for item in data.get("suggestions", []):
        try:
            severity = Severity(item.get("severity", "info"))
        except ValueError:
            severity = Severity.INFO
        sources = [
            as_source(get_document(sid))  # type: ignore[arg-type]
            for sid in item.get("source_ids", [])
            if get_document(sid)
        ]
        out.append(
            Suggestion(
                id=clinical_rules._sid(),
                phase=patient.phase,
                type=_phase_to_type(patient.phase),
                title=item.get("title", "Suggerimento"),
                detail=item.get("detail", ""),
                severity=severity,
                sources=sources,
                status=SuggestionStatus.PENDING,
            )
        )
    return out


def _phase_to_type(phase: Phase) -> str:
    return {
        Phase.TRIAGE: "priority_code",
        Phase.MEDICAL_TAKE_CHARGE: "diagnostic_exam",
        Phase.RESULTS_REASSESSMENT: "reassessment_alert",
        Phase.CARE_PATHWAY: "care_pathway",
        Phase.CLOSURE: "checklist",
    }.get(phase, "suggestion")


# --------------------------------------------------------------------------- #
# Graph assembly
# --------------------------------------------------------------------------- #
def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("retrieve", _retrieve_node)
    graph.add_node("suggest", _generate_suggestions_node)
    graph.add_node("converse", _answer_node)

    graph.add_edge(START, "retrieve")
    graph.add_conditional_edges(
        "retrieve", _route, {"suggest": "suggest", "converse": "converse"}
    )
    graph.add_edge("suggest", END)
    graph.add_edge("converse", END)
    return graph.compile()


_compiled = None


def get_compiled_graph():
    global _compiled
    if _compiled is None:
        _compiled = build_graph()
    return _compiled
