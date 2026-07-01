"""Azure OpenAI client wrapper.

The POC is designed to run in two modes:

* **llm**  – when Azure OpenAI credentials are configured, the LangGraph nodes
  call the deployed chat model.
* **mock** – when credentials are absent (or a call fails), the nodes fall back
  to deterministic, clinically-plausible rule-based output so the demo always
  works offline.
"""
from __future__ import annotations

import json
import logging
from typing import Optional

from app.config import get_settings

logger = logging.getLogger("assistant.llm")

_llm = None
_llm_initialised = False


def get_llm():
    """Return a cached AzureChatOpenAI instance, or None if not configured."""
    global _llm, _llm_initialised
    if _llm_initialised:
        return _llm

    _llm_initialised = True
    settings = get_settings()
    if not settings.azure_configured:
        logger.info("Azure OpenAI not configured – running in deterministic mock mode.")
        _llm = None
        return _llm

    try:
        from langchain_openai import AzureChatOpenAI

        _llm = AzureChatOpenAI(
            api_key=settings.azure_openai_api_key,
            azure_endpoint=settings.azure_openai_endpoint,
            api_version=settings.azure_openai_api_version,
            azure_deployment=settings.azure_openai_deployment,
            temperature=0.2,
            timeout=30,
        )
        logger.info("Azure OpenAI client initialised (deployment=%s).",
                    settings.azure_openai_deployment)
    except Exception:  # pragma: no cover - defensive
        logger.exception("Failed to init Azure OpenAI client; using mock mode.")
        _llm = None
    return _llm


def llm_available() -> bool:
    return get_llm() is not None


def invoke_json(system_prompt: str, user_prompt: str) -> Optional[dict]:
    """Call the model expecting a JSON object back. Returns None on any failure.

    The caller is responsible for falling back to deterministic output.
    """
    llm = get_llm()
    if llm is None:
        return None
    try:
        from langchain_core.messages import HumanMessage, SystemMessage

        response = llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        content = response.content if isinstance(response.content, str) else str(response.content)
        return _extract_json(content)
    except Exception:  # pragma: no cover - network/parse errors
        logger.exception("LLM invocation failed; falling back to mock output.")
        return None


def invoke_text(system_prompt: str, user_prompt: str) -> Optional[str]:
    """Call the model expecting free text back. Returns None on any failure."""
    llm = get_llm()
    if llm is None:
        return None
    try:
        from langchain_core.messages import HumanMessage, SystemMessage

        response = llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        return response.content if isinstance(response.content, str) else str(response.content)
    except Exception:  # pragma: no cover
        logger.exception("LLM invocation failed; falling back to mock output.")
        return None


def _extract_json(text: str) -> Optional[dict]:
    """Best-effort extraction of a JSON object from a model response."""
    text = text.strip()
    if text.startswith("```"):
        # strip ```json ... ``` fences
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return None
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None
