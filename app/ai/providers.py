"""Central Gemini-primary, Groq-fallback text provider manager."""

from __future__ import annotations

import json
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
                    contents=(f"RELEVANT OLIVIA MEMORY:\n{memory_context}\n\n" if memory_context else "") + user_text,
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
                        {"role": "user", "content": (f"RELEVANT OLIVIA MEMORY:\n{memory_context}\n\n" if memory_context else "") + user_text},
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


    async def extract_memories(self, user_text: str) -> list[dict[str, str]]:
        """Extract durable facts using a dedicated JSON-only provider prompt."""
        if not user_text.strip():
            return []

        instruction = (
            "Extract durable memories from the user's message only. Return JSON only, "
            'with shape {"memories":[{"key":"stable_short_key","content":"factual memory"}]}. '
            "Store lasting preferences, important personal facts, ongoing plans, commitments, "
            "and explicit corrections only. Do not store greetings, jokes, temporary status, "
            "one-time questions, passwords, API keys, financial credentials, sensitive intimate "
            "details, or guesses. Never infer. Maximum 5 items. Use stable keys. "
            "If nothing qualifies, return {\"memories\":[]}."
            "\\nUSER MESSAGE:\\n" + user_text
        )
        raw = ""
        if self.gemini_client is not None:
            try:
                response = await self.gemini_client.aio.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=instruction,
                    config={"temperature": 0.1},
                )
                raw = (getattr(response, "text", None) or "").strip()
            except Exception as exc:
                self.logger.warning("Gemini memory extraction failed: %s", exc)
        if not raw and self.groq_client is not None:
            try:
                response = await self.groq_client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "system", "content": "Return valid JSON only. Follow the extraction instructions exactly."},
                              {"role": "user", "content": instruction}],
                    temperature=0.1,
                )
                choices = getattr(response, "choices", None) or []
                raw = (getattr(getattr(choices[0], "message", None), "content", None) or "").strip() if choices else ""
            except Exception:
                self.logger.exception("Groq memory extraction fallback failed.")
        try:
            cleaned = raw
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\\n", 1)[-1].rsplit("```", 1)[0].strip()
            payload = json.loads(cleaned)
        except (json.JSONDecodeError, TypeError, ValueError):
            self.logger.warning("OLIVIA memory extraction returned no valid JSON.")
            return []
        entries = payload.get("memories", []) if isinstance(payload, dict) else []
        if not isinstance(entries, list):
            return []
        memories: list[dict[str, str]] = []
        for entry in entries[:5]:
            if not isinstance(entry, dict):
                continue
            key, value = entry.get("key"), entry.get("content")
            if isinstance(key, str) and isinstance(value, str):
                key, value = key.strip()[:120], value.strip()[:1000]
                if key and value:
                    memories.append({"key": key, "content": value})
        return memories

