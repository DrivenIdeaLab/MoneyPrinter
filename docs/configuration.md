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
## Broadcast Shorts Engine, Kinetic Captions & Automated QC (W1 Batch 2)

- `EDGE_TTS_PITCH` (optional, default `+0Hz`): Pitch prosody adjustment for `edge-tts` neural voices (e.g., `+1Hz`).
- **Kinetic Word-Highlighted Captions (`Backend/captions.py`):** Generates ASS subtitles from `edge-tts` `WordBoundary` timestamps with gold active-word highlighting strictly inside YouTube Shorts UI safe zones (`x=60..930`, `y=384..1440`).
- **FFmpeg Broadcast Compositor (`Backend/visuals.py`):** Pure FFmpeg filtergraph replacing slow frame-by-frame Python MoviePy compositing — supports alternating Ken Burns pan/tilt motion, `xfade` transitions, subtle vignette scrim, step-badged safe-zone callout cards, animated safe-zone progress bar, disclaimer strip, and `libass` subtitle burn-in (~0.53 min/asset on CPU vs ~4.94 min/asset previously).
- **Automated Publish-Guard & Whisper QC (`Backend/qc.py`):** Validates `ffprobe` specs (`1080x1920`, H.264/AAC, 20–45s), FFmpeg `volumedetect`/`silencedetect` (`dead_silence_at_0s=false`), SHA-256 hash, 3-frame visual extraction, and local CPU `faster-whisper` (`base.en`, `float32`, $0 external spend) transcript accuracy (`>=85%`).

## Quality Bar v2, Copy-Consistency QC & Homelab Asset Loader (W1 Batch 3)

- `HOMELAB_ARTIFACTS_DIR` (optional, default `/workspace/MoneyPrinter-Lab/artifacts/mp1`): Directory scanned by `Backend/homelab_assets.py` for rendered NanoBanana3 scene images (`.png`, `.jpg`, `.jpeg`, `.webp`) matched by deterministic `job_id`. Falls back gracefully to local/stock clips when homelab artifacts have not yet arrived.
- **Frame-1 Visual Proof (`Backend/visuals.py`):** `RenderSpec.frame1_visual_proof=True` keeps seconds `0.0s-1.0s` clear of chapter/hook text cards so Shorts open immediately on photorealistic visual proof. Still images from NanoBanana3 feed directly into the FFmpeg Ken Burns + `xfade` compositor via `-loop 1`.
- **Strict Copy-Consistency QC (`Backend/qc.py`):** `validate_template_copy_consistency()` blocks renders on cross-pillar card label mismatches, copy-pasted/wrong tradie disclaimers, script-vs-overlay numeric drift, duplicate slugs across batches, and title length (>60 chars).
- **Direct Amazon AU `dp/<ASIN>?tag=mp1-home-22` Validation (`Backend/qc.py`):** `validate_amazon_au_product_link()` rejects generic `/s?k=` search URLs on Quality Bar v2 commercial Shorts, enforces exact `https://www.amazon.com.au/dp/<10-char-ASIN>?tag=mp1-home-22` format + Amazon Associates disclosure in both description and pinned comment, and enforces zero affiliate links on safety-only electrical Shorts.
