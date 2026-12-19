# Configuration

MoneyPrinter reads configuration from `.env` (project root).

Use `.env.example` as your template.

## Required

| Variable | Description |
|---|---|
| `TIKTOK_SESSION_ID` | TikTok session cookie (`sessionid`) required at startup. |
| `PEXELS_API_KEY` or `PIXABAY_API_KEY` | At least one stock video API key is required. Pixabay Video API (`PIXABAY_API_KEY`) is supported natively with automatic Pexels/Pixabay fallback. |

## Optional

| Variable | Description | Default |
|---|---|---|
| `STOCK_VIDEO_PROVIDER` | Optional preferred stock video provider (`pixabay` or `pexels`). Auto-selects valid key and falls back if empty. | auto |
| `TTS_PROVIDER` | Speech engine (`edge` for Microsoft Edge Neural TTS with exact word-boundary captions and TikTok fallback, or `tiktok`). | `edge` |
| `EDGE_TTS_VOICE` | Neural voice name for `edge-tts` (e.g. `en-AU-WilliamNeural`, `en-AU-NatashaNeural`). | `en-AU-WilliamNeural` |
| `EDGE_TTS_RATE` | Speaking rate adjustment for `edge-tts` (e.g. `+7%`). | `+7%` |
| `IMAGEMAGICK_BINARY` | Absolute path to ImageMagick executable. If empty, auto-detected from `PATH`. | auto-detect |
| `OLLAMA_BASE_URL` | Ollama server base URL used for model listing and chat generation. | `http://localhost:11434` |
| `OLLAMA_MODEL` | Fallback model if frontend does not send a value. | `llama3.1:8b` |
| `ASSEMBLY_AI_API_KEY` | If set, subtitles are generated with AssemblyAI; otherwise local subtitle generation is used. | empty |
| `POSTGRES_DB` | Database name for Docker Postgres service. | `moneyprinter` |
| `POSTGRES_USER` | Database user for Docker Postgres service. | `moneyprinter` |
| `POSTGRES_PASSWORD` | Database password for Docker Postgres service. | `moneyprinter` |
| `DATABASE_URL` | SQLAlchemy DSN used by API and worker (`postgresql+psycopg://...` or `sqlite:///...`). | `sqlite:///moneyprinter.db` |

## AU Home Services Templates & Safe Zones

- Versioned prompt templates for Australian home maintenance Shorts (`aircon`, `plumbing`, `electrical`) live in `Backend/templates/au_home_services.py`.
- Captions, structured on-screen callout cards, and licensed-tradie disclaimers are clamped strictly inside YouTube Shorts UI safe zones (`y` in `384..1440`, `x` in `60..930` on `1080x1920`).

## Notes

- Ollama models shown in the frontend are fetched from backend endpoint `/api/models`, which queries `OLLAMA_BASE_URL/api/tags`.
- Pull models before use, for example:

```bash
ollama pull llama3.1:8b
```

- If ImageMagick is not discovered automatically, set `IMAGEMAGICK_BINARY` explicitly.
- New architecture uses a database-backed job queue. In Docker, use Postgres via `DATABASE_URL`.
