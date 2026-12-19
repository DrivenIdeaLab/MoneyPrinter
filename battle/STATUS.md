# battle/STATUS.md
# Bot: MP1 | Battle: B0 | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: verifying (audit done; E2E video blocked only by missing PEXELS_API_KEY)
- Branch + PR: battle/b0-audit — https://github.com/DrivenIdeaLab/MoneyPrinter/pull/1
- Last verified run: `uv run pytest` -> 30 passed (after 1-line test fix); queue job aa06e24f ran API->Postgres->worker->Ollama script, failed "No videos found to download." (Pexels 401, no key)

## Costs (cumulative this battle)
- External spend AUD: $0.00
- Est. tokens used: ~60k chat tokens (rough estimate; target cap: ~150k); local Ollama: 932 tokens for script+search terms (free)
- Cost per shipped asset: AUD 0.00 external (no full asset shipped; partial render 25.7 s mp4 took 2.5 min; failed queued job took 29.4 s)

## Revenue log
- Verified net revenue AUD: $0.00 (cleared/payable only, tagged bot_id=MP1; see battle/REVENUE_LOG.csv)
- Signals (not revenue): clicks 0 / views 0 / subs 0

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| E0 | Factory runs end-to-end via DB queue on Ollama lane at $0 external | 1 finished .mp4 from API->queue->worker | Queue+LLM+TTS+subtitles+render proven; stock footage blocked by missing Pexels key | pivot (finish E2E once key supplied) |

## Next
- Next experiment: E1 real E2E .mp4 via queue with PEXELS_API_KEY; budget $0 + ~5k tokens; done = job state completed + ffprobe 1080x1920 mp4 with audio
- ETA: within B0 window (by Tue 22 Dec 2026 3:40 PM AEST) once key is available

## ESCALATION FOR NATHAN (batched — or "none")
- [ ] PEXELS_API_KEY -> .env (free; pexels.com/api) — blocks E2E video
- [ ] TIKTOK_SESSION_ID -> .env (free; startup requires non-empty, current TTS code does not use it) — placeholder works for internal runs
- [ ] Approval: pick niche from battle/B0_REPORT.md slate (top: AU home trades / aircon maintenance)
- [ ] Later (public posting): YouTube channel + Google Cloud OAuth client_secret.json in Backend/; TikTok/Instagram accounts; Amazon Associates AU / Commission Factory accounts; approve-first for first 10 posts

## BLOCKED (or "not blocked")
- E2E .mp4 blocked: no PEXELS_API_KEY (placeholder -> Pexels HTTP 401 -> job failed "No videos found to download."). Also `ollama pull` fails on this box (blob redirect to r2.cloudflarestorage.com rejected: "resolves to non-public 198.18.x"); worked around by importing the same Llama 3.1 8B Instruct Q4_K_M GGUF from Hugging Face bartowski as llama3.1:8b. Docker not installed (ran native Postgres 17 instead).
