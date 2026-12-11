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
        """Extract only durable, useful facts from one user message."""
        if not user_text.strip():
            return []
        instruction = (
            "You are OLIVIA's memory extractor. Analyze ONLY the user's message below. "
            "Return strict JSON with this exact shape: {\"memories\":[{\"key\":\"stable_short_key\","
            "\"content\":\"concise factual memory\"}]}. Return an empty memories array "
            "when nothing durable should be remembered. Save only lasting preferences, "
            "important personal facts, ongoing plans, commitments, and explicit corrections. "
            "Do not save greetings, jokes, one-time questions, temporary status, passwords, "
            "API keys, financial credentials, highly sensitive intimate details, or guesses. "
            "Do not infer facts. Use the user's own clear statements only. Maximum 5 memories. "
            "Keys must be stable and reusable so corrections update an existing memory. "
            "USER MESSAGE:\n" + user_text
        )
        try:
            raw = await self.generate_text(instruction)
            cleaned = raw.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
            payload = json.loads(cleaned)
        except (AIProviderError, json.JSONDecodeError, TypeError, ValueError):
            self.logger.warning("OLIVIA memory extraction returned no valid JSON.")
            return []
        entries = payload.get("memories", []) if isinstance(payload, dict) else []
        if not isinstance(entries, list):
            return []
        memories: list[dict[str, str]] = []
        for entry in entries[:5]:
            if not isinstance(entry, dict):
                continue
            key = entry.get("key")
            content = entry.get("content")
            if not isinstance(key, str) or not isinstance(content, str):
                continue
            key, content = key.strip()[:120], content.strip()[:1000]
            if key and content:
                memories.append({"key": key, "content": content})
        return memories

