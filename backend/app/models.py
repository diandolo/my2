"""Pydantic data models shared across the API and the LangGraph agent."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field


# --------------------------------------------------------------------------- #
# Enumerations
# --------------------------------------------------------------------------- #
class Role(str, Enum):
    """User profiles required by the POC."""

    NURSE = "nurse"          # Infermiere di triage
    DOCTOR = "doctor"        # Medico di Pronto Soccorso


class Phase(str, Enum):
    """Phases of the ER clinical-assistance pathway."""

    TRIAGE = "triage"
    MEDICAL_TAKE_CHARGE = "medical_take_charge"
    RESULTS_REASSESSMENT = "results_reassessment"
    CARE_PATHWAY = "care_pathway"
    CLOSURE = "closure"


class ClinicalEventType(str, Enum):
    """Application/clinical triggers that drive proactive support."""

    TRIAGE_COMPLETED = "triage_completed"
    TAKE_CHARGE = "take_charge"
    LAB_RESULTS_AVAILABLE = "lab_results_available"
    URINE_RESULTS_AVAILABLE = "urine_results_available"
    VITALS_UPDATED = "vitals_updated"
    CLINICAL_REASSESSMENT = "clinical_reassessment"
    PROTOCOL_DECISION = "protocol_decision"


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class SuggestionStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    IGNORED = "ignored"


# --------------------------------------------------------------------------- #
# Clinical domain
# --------------------------------------------------------------------------- #
class VitalSigns(BaseModel):
    temperature_c: Optional[float] = None
    heart_rate_bpm: Optional[int] = None
    systolic_bp_mmhg: Optional[int] = None
    diastolic_bp_mmhg: Optional[int] = None
    respiratory_rate: Optional[int] = None
    spo2_percent: Optional[int] = None
    recorded_at: Optional[datetime] = None


class LabResult(BaseModel):
    name: str
    value: str
    unit: str = ""
    reference_range: str = ""
    flag: Literal["normal", "high", "low", "critical"] = "normal"


class TriageData(BaseModel):
    access_reason: str = ""
    symptoms: list[str] = Field(default_factory=list)
    anamnesis: str = ""
    comorbidities: list[str] = Field(default_factory=list)
    frailty: bool = False
    vitals: VitalSigns = Field(default_factory=VitalSigns)
    proposed_priority_code: Optional[str] = None   # left to the operator to confirm


class DocumentSource(BaseModel):
    """A validated documentary reference backing a suggestion."""

    id: str
    title: str
    reference: str


class Suggestion(BaseModel):
    id: str
    phase: Phase
    type: str
    title: str
    detail: str                       # synthetic clinical motivation
    severity: Severity = Severity.INFO
    sources: list[DocumentSource] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=lambda: ["accept", "ignore", "deepen"])
    status: SuggestionStatus = SuggestionStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ChecklistItem(BaseModel):
    label: str
    value: str = ""
    complete: bool = False


class TimelineEntry(BaseModel):
    at: datetime = Field(default_factory=datetime.utcnow)
    label: str
    detail: str = ""
    actor: str = "system"


class Patient(BaseModel):
    id: str
    name: str
    age: int
    sex: str
    frailty: bool
    comorbidities: list[str]
    phase: Phase
    triage: TriageData
    vitals_history: list[VitalSigns] = Field(default_factory=list)
    labs: list[LabResult] = Field(default_factory=list)
    urine: list[LabResult] = Field(default_factory=list)
    therapies: list[str] = Field(default_factory=list)
    consults: list[str] = Field(default_factory=list)
    confirmed_priority_code: Optional[str] = None
    final_destination: Optional[str] = None
    suggestions: list[Suggestion] = Field(default_factory=list)
    timeline: list[TimelineEntry] = Field(default_factory=list)


# --------------------------------------------------------------------------- #
# API request/response payloads
# --------------------------------------------------------------------------- #
class TriageSubmission(BaseModel):
    access_reason: str
    symptoms: list[str]
    anamnesis: str = ""
    comorbidities: list[str] = Field(default_factory=list)
    frailty: bool = False
    vitals: VitalSigns
    proposed_priority_code: Optional[str] = None


class ConfirmPriorityRequest(BaseModel):
    priority_code: str


class SuggestionActionRequest(BaseModel):
    action: Literal["accept", "ignore", "deepen"]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    question: str
    user_role: Role
    history: list[ChatMessage] = Field(default_factory=list)
    suggestion_id: Optional[str] = None   # set when "deepen" opens the chat


class ChatResponse(BaseModel):
    answer: str
    sources: list[DocumentSource] = Field(default_factory=list)
    mode: Literal["llm", "mock"]


class SuggestionsResponse(BaseModel):
    suggestions: list[Suggestion]
    mode: Literal["llm", "mock"]


class EventRequest(BaseModel):
    event: ClinicalEventType
