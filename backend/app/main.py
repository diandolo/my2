"""FastAPI application entry point for the ER digital-assistant POC."""
from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.graph.llm import llm_available
from app.routers import assistant as assistant_router
from app.routers import events as events_router
from app.routers import patients as patients_router

logging.basicConfig(level=logging.INFO)

settings = get_settings()

app = FastAPI(
    title="Assistente Digitale Pronto Soccorso – POC",
    description=(
        "Backend FastAPI + LangGraph + Azure OpenAI per l'assistente digitale "
        "al percorso clinico in Pronto Soccorso. Fornisce supporto proattivo "
        "(suggerimenti/notifiche) e conversazionale, senza mai sostituire la "
        "decisione dell'operatore sanitario."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(patients_router.router)
app.include_router(assistant_router.router)
app.include_router(events_router.router)


@app.get("/api/health", tags=["health"])
def health() -> dict:
    """Report service status and whether Azure OpenAI is wired up."""
    return {
        "status": "ok",
        "ai_mode": "llm" if llm_available() else "mock",
        "azure_configured": settings.azure_configured,
    }
