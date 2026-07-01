"""Clinical/application event triggers that drive proactive support."""
from __future__ import annotations

from fastapi import APIRouter, Query

from app.models import EventRequest, Role, SuggestionsResponse
from app.services import assistant

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=SuggestionsResponse)
def trigger_event(payload: EventRequest, user_role: Role = Query(...)) -> SuggestionsResponse:
    """Simulate a clinical event (lab results, vitals update, ...).

    Advances the patient state and returns freshly generated proactive
    suggestions for the resulting phase.
    """
    return assistant.handle_event(payload.event, user_role)
