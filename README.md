# OLIVIA

Modular Telegram personality and game platform.

## Current implementation status

- Foundation, validated configuration, and console/rotating-file logging are present.
- Telegram polling entry point and a temporary message-acknowledgement handler are present.
- Personality instructions and prompt regression checks are present.
- Gemini-primary/Groq-fallback **text** provider manager is connected to Telegram text messages. Image/audio/video processing, persistent memory, games, and owner controls are **not implemented yet**. Non-text media currently receives an honest not-yet-supported response.

## Deployment targets

The same codebase supports Heroku and VPS deployments. Run only one active instance of the Telegram polling bot for a given bot token; multiple long-polling instances can cause Telegram getUpdates conflicts.

### Heroku: Python buildpack

1. Create a Heroku app and connect this GitHub repository.
2. Set Config Vars using the variable names in `.env.example`.
3. Deploy the `main` branch.
4. In Resources, enable the `worker` process declared in `Procfile`.
5. Check worker logs. The bot uses Gemini for text replies when configured and falls back to Groq if Gemini fails. Without either key, it remains in test-reply mode.

### Heroku: Container Stack

The repository includes `heroku.yml`. Select the Container Stack for the Heroku app, set the same Config Vars, and deploy. The worker command is `python -m app.main`. The Docker image uses the same `Dockerfile` as VPS deployment.

### VPS: Docker Compose

1. Install Docker Engine and the Docker Compose plugin on the VPS.
2. Clone this repository on the VPS.
3. Copy `.env.example` to `.env` and fill in real values. Never commit or share this file.
4. Start the worker with `docker compose up -d --build`.
5. Inspect output with `docker compose logs -f olivia`.
6. Stop it with `docker compose down`.

Docker Compose restarts the worker after a crash and stores the container's log directory in a named volume. MongoDB is planned as the persistent data store; local container storage must not be treated as the bot's long-term memory database.

## Configuration

Required to start the current Telegram test worker:

- `TELEGRAM_BOT_TOKEN`

Required for AI-generated text replies (at least one provider key; both are recommended for fallback):

- `GEMINI_API_KEY`
- `GROQ_API_KEY`

Optional until their corresponding modules are implemented:

- `MONGODB_URI` (required for chat registration and owner broadcasts)
- `MONGODB_DATABASE`
- `SUDO_USER_IDS`
- `LOG_LEVEL`
- `TIMEZONE`

Keep real credentials in the hosting provider's secret/configuration settings or in a local `.env` file. Never commit credentials.

## Local development

Use Python 3.12:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.main
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Architecture commitments

- One central brain, personality, and memory architecture.
- Gemini primary and Groq fallback behind one provider manager.
- MongoDB Atlas for persistent memory and conversation context.
- Private-chat information must never leak into groups or other users' chats.
- Separate modules for Telegram, personality, media, voice, games, memory, and database.
- Owner panel: `/owner` in the owner's private chat; broadcast drafts require an explicit confirmation before sending.
- Broadcast recipients are chats that have interacted with OLIVIA and are stored in MongoDB. This is not a public Telegram-wide broadcast directory.
- Image, audio/voice-note, and video understanding must be implemented as real media-processing pipelines. Prompt instructions alone do not provide media capabilities.
- Secrets stay outside Git.
