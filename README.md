# OLIVIA

Modular Telegram personality and game platform.

## Project status

**Phase 1: Foundation, configuration, and logging.** The initial package structure, validated configuration loader, and application logging are in place. Telegram runtime, AI provider integration, database connections, and game features are not implemented yet.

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
4. Copy `.env.example` to `.env` and fill in credentials locally.
5. Keep the real `.env` file off GitHub.

## Configuration and logging checks

Run the configuration tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

The configuration loader reads environment variables and validates timezone, log level, and owner ID formatting. Service credentials are checked only when the related feature is started, so the project can be inspected and tested before API credentials are added. The logging service writes readable messages to the console and to a rotating `logs/olivia.log` file. Repeated setup does not add duplicate handlers.

The bot cannot run yet. Telegram handlers and the application entry point will be added in a later phase.
