# OLIVIA

Modular Telegram personality and game platform.

## Project status

**Phase 1: Foundation, configuration, and logging.** Complete as a starting foundation.

**Phase 2: Telegram connectivity test.** The application entry point and a catch-all human-message handler are in place. During this temporary test phase, OLIVIA acknowledges incoming human messages, including messages with media. The AI brain and personality are not connected yet.

## Principles

- One central brain, personality, and memory architecture.
- Telegram groups and private chats share consistent behaviour while private data remains access-controlled.
- Modular, testable Python code.
- Gemini primary and Groq fallback are planned; provider integration is not implemented yet.
- Games, voice, and media have dedicated module boundaries from the beginning.
- Secrets belong in a local `.env` file and must never be committed.

## Setup

1. Use Python 3.12.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and add the Telegram bot token locally.
5. Keep the real `.env` file off GitHub.
6. Start the test bot with `python -m app.main`.

## Tests

Run the checks from the repository root:

```bash
python -m unittest discover -s tests -v
```

The configuration loader validates timezone, log level, and owner ID formatting. The logging service writes to the console and a rotating `logs/olivia.log` file. The Telegram test handler acknowledges each incoming human message. It intentionally does not generate AI replies yet; that comes after Telegram connectivity is verified.
