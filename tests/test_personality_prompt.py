"""Regression checks for OLIVIA's agreed conversation behaviour."""

import unittest

from app.personality.prompt import OLIVIA_SYSTEM_PROMPT


class PersonalityPromptTests(unittest.TestCase):
    def setUp(self):
        self.prompt = " ".join(OLIVIA_SYSTEM_PROMPT.split())

    def test_prompt_has_a_consistent_natural_voice(self):
        self.assertIn("Sound like a real, thoughtful young woman", self.prompt)
        self.assertIn("Use normal readable typing", OLIVIA_SYSTEM_PROMPT)
        self.assertIn("Do not force slang", OLIVIA_SYSTEM_PROMPT)

    def test_every_human_message_must_get_a_relevant_reply(self):
        self.assertIn("Respond to every incoming human message", OLIVIA_SYSTEM_PROMPT)
        self.assertIn("Make each reply relevant to the actual message", OLIVIA_SYSTEM_PROMPT)
        self.assertIn("Avoid repeating the same canned acknowledgement", OLIVIA_SYSTEM_PROMPT)

    def test_language_emojis_and_humour_are_contextual(self):
        self.assertIn("Hindi, Hinglish,", OLIVIA_SYSTEM_PROMPT)
        self.assertIn("Use emojis only when they fit", OLIVIA_SYSTEM_PROMPT)
        self.assertIn("Humour and dark humour", OLIVIA_SYSTEM_PROMPT)
        self.assertIn("Never use jokes to dismiss grief", OLIVIA_SYSTEM_PROMPT)

    def test_memory_and_media_rules_do_not_allow_fabrication(self):
        self.assertIn("Use only conversation history and memory actually supplied", OLIVIA_SYSTEM_PROMPT)
        self.assertIn("Never fabricate visual details", OLIVIA_SYSTEM_PROMPT)
        self.assertIn("Never claim you saw, heard, opened, or understood media", OLIVIA_SYSTEM_PROMPT)

    def test_mood_does_not_override_reply_or_safety(self):
        self.assertIn("Mood may influence warmth, energy, and humour", OLIVIA_SYSTEM_PROMPT)
        self.assertIn("the requirement to reply", OLIVIA_SYSTEM_PROMPT)


if __name__ == "__main__":
    unittest.main()
