# OLIVIA

Modular Telegram personality and game platform.

## Project status

**Phase 1: Foundation.** Initial package structure and safe configuration placeholders are being established. No bot runtime or game features are implemented yet.

## Principles

- One central brain, personality, and memory architecture.
- Telegram groups and private chats share consistent behaviour while private data remains access-controlled.
- Modular, testable Python code.
- Gemini primary and Groq fallback are planned; provider integration is not implemented yet.
- Games, voice, and media have dedicated module boundaries from the beginning.
- Secrets belong in a local `.env` file and must never be committed.

## Setup

1. Use Python 3.12.
2. Create a virtual environment.
3. Install dependencies with `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and fill credentials locally.

The bot cannot run yet. Telegram handlers and the application entry point will be added in a later tested step.
