"""Tests for OLIVIA's Gemini-first, Groq-fallback provider manager."""

import logging
import unittest
from types import SimpleNamespace

from app.ai.providers import AIProviderError, AIProviderManager


class FakeGeminiModels:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = 0

    async def generate_content(self, **kwargs):
        self.calls += 1
        if self.error:
            raise self.error
        return SimpleNamespace(text=self.response)


class FakeGroqCompletions:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = 0

    async def create(self, **kwargs):
        self.calls += 1
        if self.error:
            raise self.error
        message = SimpleNamespace(content=self.response)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class AIProviderManagerTests(unittest.IsolatedAsyncioTestCase):
    async def test_gemini_is_used_before_groq(self):
        gemini_models = FakeGeminiModels(response="Gemini reply")
        groq_completions = FakeGroqCompletions(response="Groq reply")
        manager = AIProviderManager(
            gemini_client=SimpleNamespace(
                aio=SimpleNamespace(models=gemini_models)
            ),
            groq_client=SimpleNamespace(
                chat=SimpleNamespace(completions=groq_completions)
            ),
            logger=logging.getLogger("olivia.test"),
        )

        reply = await manager.generate_text("Hello")

        self.assertEqual(reply, "Gemini reply")
        self.assertEqual(gemini_models.calls, 1)
        self.assertEqual(groq_completions.calls, 0)

    async def test_groq_is_used_when_gemini_fails(self):
        gemini_models = FakeGeminiModels(error=RuntimeError("Gemini unavailable"))
        groq_completions = FakeGroqCompletions(response="Groq fallback")
        manager = AIProviderManager(
            gemini_client=SimpleNamespace(
                aio=SimpleNamespace(models=gemini_models)
            ),
            groq_client=SimpleNamespace(
                chat=SimpleNamespace(completions=groq_completions)
            ),
            logger=logging.getLogger("olivia.test"),
        )

        reply = await manager.generate_text("Hello")

        self.assertEqual(reply, "Groq fallback")
        self.assertEqual(gemini_models.calls, 1)
        self.assertEqual(groq_completions.calls, 1)

    async def test_error_when_no_provider_is_configured(self):
        manager = AIProviderManager(logger=logging.getLogger("olivia.test"))
        self.assertFalse(manager.is_configured)
        with self.assertRaises(AIProviderError):
            await manager.generate_text("Hello")

    async def test_empty_input_is_rejected(self):
        manager = AIProviderManager(logger=logging.getLogger("olivia.test"))
        with self.assertRaises(ValueError):
            await manager.generate_text("   ")

    async def test_memory_extraction_accepts_only_valid_memory_fields(self):
        gemini_models = FakeGeminiModels(
            response='{"memories":[{"key":"preferred_language","content":"User prefers Hinglish."},{"key":"","content":"invalid"}]}'
        )
        manager = AIProviderManager(
            gemini_client=SimpleNamespace(
                aio=SimpleNamespace(models=gemini_models)
            ),
            logger=logging.getLogger("olivia.test"),
        )

        memories = await manager.extract_memories("I prefer Hinglish.")

        self.assertEqual(
            memories,
            [{"key": "preferred_language", "content": "User prefers Hinglish."}],
        )

    async def test_memory_extraction_returns_empty_for_invalid_json(self):
        gemini_models = FakeGeminiModels(response="not json")
        manager = AIProviderManager(
            gemini_client=SimpleNamespace(
                aio=SimpleNamespace(models=gemini_models)
            ),
            logger=logging.getLogger("olivia.test"),
        )

        self.assertEqual(await manager.extract_memories("Hello"), [])


if __name__ == "__main__":
    unittest.main()
