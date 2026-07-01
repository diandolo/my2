"""Helpers to turn the patient state into text for prompts / retrieval."""
from __future__ import annotations

from app.models import Patient, VitalSigns


def _fmt_vitals(v: VitalSigns) -> str:
    parts = []
    if v.temperature_c is not None:
        parts.append(f"T {v.temperature_c}°C")
    if v.heart_rate_bpm is not None:
        parts.append(f"FC {v.heart_rate_bpm} bpm")
    if v.systolic_bp_mmhg is not None:
        parts.append(f"PA {v.systolic_bp_mmhg}/{v.diastolic_bp_mmhg} mmHg")
    if v.respiratory_rate is not None:
        parts.append(f"FR {v.respiratory_rate}/min")
    if v.spo2_percent is not None:
        parts.append(f"SpO2 {v.spo2_percent}%")
    return ", ".join(parts) if parts else "n/d"


def patient_summary(patient: Patient) -> str:
    """A compact clinical summary used both for retrieval and LLM prompts."""
    t = patient.triage
    latest_vitals = patient.vitals_history[-1] if patient.vitals_history else t.vitals
    lines = [
        f"Paziente: {patient.name}, {patient.age} anni, sesso {patient.sex}.",
        f"Fragilità: {'sì' if patient.frailty else 'no'}. "
        f"Comorbidità: {', '.join(patient.comorbidities) or 'nessuna'}.",
        f"Fase del percorso: {patient.phase.value}.",
        f"Motivo di accesso: {t.access_reason}.",
        f"Sintomi: {', '.join(t.symptoms) or 'n/d'}.",
        f"Anamnesi: {t.anamnesis or 'n/d'}.",
        f"Parametri vitali attuali: {_fmt_vitals(latest_vitals)}.",
    ]
    if patient.confirmed_priority_code:
        lines.append(f"Codice di priorità confermato: {patient.confirmed_priority_code}.")
    elif t.proposed_priority_code:
        lines.append(f"Codice di priorità proposto (da confermare): {t.proposed_priority_code}.")
    if patient.labs:
        labs = "; ".join(f"{l.name}: {l.value}{l.unit} [{l.flag}]" for l in patient.labs)
        lines.append(f"Esami ematochimici: {labs}.")
    if patient.urine:
        urine = "; ".join(f"{l.name}: {l.value} [{l.flag}]" for l in patient.urine)
        lines.append(f"Esame urine: {urine}.")
    if patient.therapies:
        lines.append(f"Terapie somministrate: {', '.join(patient.therapies)}.")
    if patient.consults:
        lines.append(f"Consulenze: {', '.join(patient.consults)}.")
    if patient.final_destination:
        lines.append(f"Destinazione finale proposta: {patient.final_destination}.")
    return "\n".join(lines)


def retrieval_query(patient: Patient, extra: str = "") -> str:
    """Build a keyword-rich query for the knowledge-base retriever."""
    t = patient.triage
    tokens = [
        patient.phase.value,
        t.access_reason,
        " ".join(t.symptoms),
        " ".join(l.name for l in patient.labs),
        " ".join(l.name for l in patient.urine),
        extra,
    ]
    return " ".join(tokens).lower()
