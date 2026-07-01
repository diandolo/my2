"""In-memory simulated patient store for the POC.

A single fragile adult patient is modelled, matching the clinical case in the
requirements. Clinical events (lab results, vitals updates, ...) mutate the
patient state so the demo can be driven step by step. Everything lives in
memory and is reset on process restart / via the reset endpoint.
"""
from __future__ import annotations

from datetime import datetime

from app.models import (
    LabResult,
    Patient,
    Phase,
    TimelineEntry,
    TriageData,
    VitalSigns,
)

PATIENT_ID = "PZ-0001"


def build_initial_patient() -> Patient:
    """The starting simulated case: fragile adult, febrile, at triage."""
    initial_vitals = VitalSigns(
        temperature_c=39.2,
        heart_rate_bpm=118,
        systolic_bp_mmhg=98,
        diastolic_bp_mmhg=60,
        respiratory_rate=22,
        spo2_percent=95,
        recorded_at=datetime.utcnow(),
    )
    return Patient(
        id=PATIENT_ID,
        name="Rossi Maria",
        age=78,
        sex="F",
        frailty=True,
        comorbidities=["Diabete mellito tipo 2", "Ipertensione arteriosa", "IRC lieve"],
        phase=Phase.TRIAGE,
        triage=TriageData(
            access_reason="Febbre, brividi e peggioramento dello stato generale",
            symptoms=["Febbre elevata", "Brividi", "Dolore addominale", "Dolore lombare"],
            anamnesis="Paziente anziana fragile con comorbidità; peggioramento nelle ultime 24-48h.",
            comorbidities=["Diabete mellito tipo 2", "Ipertensione arteriosa", "IRC lieve"],
            frailty=True,
            vitals=initial_vitals,
            proposed_priority_code=None,
        ),
        vitals_history=[initial_vitals],
        timeline=[
            TimelineEntry(
                label="Accesso in Pronto Soccorso",
                detail="Paziente adulto fragile con febbre, brividi e peggioramento generale.",
                actor="system",
            )
        ],
    )


# ---- The scripted clinical events used to drive the demo -------------------- #
LAB_RESULTS = [
    LabResult(name="Globuli bianchi (WBC)", value="18.4", unit="10^3/µL",
              reference_range="4.0-10.0", flag="high"),
    LabResult(name="Neutrofili", value="88", unit="%", reference_range="40-70", flag="high"),
    LabResult(name="PCR", value="210", unit="mg/L", reference_range="< 5", flag="critical"),
    LabResult(name="Procalcitonina", value="8.4", unit="ng/mL",
              reference_range="< 0.5", flag="critical"),
    LabResult(name="Lattato", value="3.8", unit="mmol/L", reference_range="< 2.0", flag="high"),
    LabResult(name="Creatinina", value="1.9", unit="mg/dL", reference_range="0.6-1.1", flag="high"),
]

URINE_RESULTS = [
    LabResult(name="Leucociti urinari", value="++++", reference_range="assenti", flag="high"),
    LabResult(name="Nitriti", value="Positivi", reference_range="negativi", flag="high"),
    LabResult(name="Esterasi leucocitaria", value="Positiva", reference_range="negativa", flag="high"),
]

UPDATED_VITALS = VitalSigns(
    temperature_c=39.6,
    heart_rate_bpm=126,
    systolic_bp_mmhg=88,
    diastolic_bp_mmhg=54,
    respiratory_rate=26,
    spo2_percent=93,
    recorded_at=datetime.utcnow(),
)


class PatientStore:
    """Holds the single simulated patient for the POC."""

    def __init__(self) -> None:
        self._patient = build_initial_patient()

    def reset(self) -> Patient:
        self._patient = build_initial_patient()
        return self._patient

    def get(self) -> Patient:
        return self._patient

    def add_timeline(self, label: str, detail: str = "", actor: str = "system") -> None:
        self._patient.timeline.append(
            TimelineEntry(label=label, detail=detail, actor=actor)
        )


store = PatientStore()
