"""Digital-assistant endpoints (proactive suggestions + conversational chat)."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.models import (
    ChatRequest,
    ChatResponse,
    Role,
    Suggestion,
    SuggestionActionRequest,
    SuggestionsResponse,
)
from app.services import assistant

router = APIRouter(prefix="/api/assistant", tags=["assistant"])


@router.post("/suggestions", response_model=SuggestionsResponse)
def suggestions(user_role: Role = Query(...)) -> SuggestionsResponse:
    """Proactive support: (re)generate suggestions for the current phase."""
    return assistant.generate_suggestions(user_role)


@router.post("/suggestions/{suggestion_id}/action", response_model=Suggestion)
def suggestion_action(suggestion_id: str, payload: SuggestionActionRequest) -> Suggestion:
    result = assistant.apply_suggestion_action(suggestion_id, payload.action)
    if result is None:
        raise HTTPException(status_code=404, detail="Suggestion not found")
    return result


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    """Conversational support: ask the assistant about the current patient."""
    return assistant.chat(
        question=payload.question,
        user_role=payload.user_role,
        history=payload.history,
        suggestion_id=payload.suggestion_id,
    )
