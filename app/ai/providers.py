"""Central Gemini-primary, Groq-fallback text provider manager."""

from __future__ import annotations

import logging
from typing import Any

from app.personality.prompt import OLIVIA_SYSTEM_PROMPT


class AIProviderError(RuntimeError):
    """Raised when no configured AI provider can return a response."""


class AIProviderManager:
    """Route text generation through Gemini first and Groq as fallback."""

    def __init__(
        self,
        *,
        gemini_api_key: str = "",
        groq_api_key: str = "",
        logger: logging.Logger | None = None,
        gemini_client: Any | None = None,
        groq_client: Any | None = None,
    ) -> None:
        self.logger = logger or logging.getLogger("olivia.ai")
        self.gemini_client = gemini_client
        self.groq_client = groq_client

        if gemini_api_key and self.gemini_client is None:
            from google import genai

            self.gemini_client = genai.Client(api_key=gemini_api_key)

        if groq_api_key and self.groq_client is None:
            from groq import AsyncGroq

            self.groq_client = AsyncGroq(api_key=groq_api_key)

    @property
    def is_configured(self) -> bool:
        return self.gemini_client is not None or self.groq_client is not None

    async def generate_text(self, user_text: str, *, memory_context: str = "") -> str:
        """Generate a reply, trying Gemini before Groq, with retrieved memory."""
        if not user_text.strip():
            raise ValueError("user_text cannot be empty.")

        failures: list[str] = []

        if self.gemini_client is not None:
            try:
                response = await self.gemini_client.aio.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=(f"RELEVANT OLIVIA MEMORY:\\n{memory_context}\\n\\n" if memory_context else "") + user_text,
                    config={
                        "system_instruction": OLIVIA_SYSTEM_PROMPT,
                        "temperature": 0.8,
                    },
                )
                answer = (getattr(response, "text", None) or "").strip()
                if answer:
                    return answer
                raise AIProviderError("Gemini returned an empty response.")
            except Exception as exc:
                self.logger.warning("Gemini request failed; trying Groq fallback: %s", exc)
                failures.append(f"Gemini: {type(exc).__name__}")

        if self.groq_client is not None:
            try:
                response = await self.groq_client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": OLIVIA_SYSTEM_PROMPT},
                        {"role": "user", "content": (f"RELEVANT OLIVIA MEMORY:\\n{memory_context}\\n\\n" if memory_context else "") + user_text},
                    ],
                    temperature=0.8,
                )
                choices = getattr(response, "choices", None) or []
                answer = (
                    getattr(getattr(choices[0], "message", None), "content", None)
                    if choices
                    else None
                )
                answer = (answer or "").strip()
                if answer:
                    return answer
                raise AIProviderError("Groq returned an empty response.")
            except Exception as exc:
                self.logger.exception("Groq fallback request failed.")
                failures.append(f"Groq: {type(exc).__name__}")

        if not failures:
            raise AIProviderError("No AI provider is configured.")
        raise AIProviderError("All configured AI providers failed (" + ", ".join(failures) + ").")
