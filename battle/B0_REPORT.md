# B0 Report — MP1 "First Blood" (2026-12-19, AEST)

Bot: MP1 | Branch: battle/b0-audit | Base: origin/main @ 2a7c6bc | External spend: $0.00 AUD

## 1. Environment (agent box)

| Item | Before | Action / after |
|---|---|---|
| Python / uv | 3.13.5 system, uv 0.13.8 | `uv sync --group dev` OK (venv Python 3.11.18) |
| ffmpeg / ffprobe | present (7.1.6) | — |
| ImageMagick | missing | installed via apt: ImageMagick 7.1.1-43 (`magick`) |
| Postgres server | client only (psql 17) | installed postgresql 17 server; local DB `moneyprinter` |
| Docker | not installed | not installed; native Postgres used instead of compose |
| Ollama | not installed | installed 0.40.24; `ollama pull llama3.1:8b` FAILS (see blockers) |
| llama3.1:8b model | none | imported bartowski/Meta-Llama-3.1-8B-Instruct-GGUF Q4_K_M from Hugging Face as `llama3.1:8b` (4.9 GB) |
| PEXELS_API_KEY | none | not available; placeholder used only to get past startup check |
| TIKTOK_SESSION_ID | none | placeholder; `grep` shows it is only read by `check_env_vars` (startup), not by TTS |

## 2. Audit commands

- `uv run python -m compileall Backend` -> exit 0 (all 13 modules compiled).
- `uv run pytest` with `.env` copied from `.env.example` (keys empty) -> exit 3, INTERNALERROR: `Backend/main.py` line 16 `check_env_vars()` -> `SystemExit: 1`; "The following environment variables are missing: PEXELS_API_KEY, TIKTOK_SESSION_ID". "no tests ran".
- Same with dummy placeholder keys, before ImageMagick install -> exit 3: "IMAGEMAGICK_BINARY is not set and no ImageMagick executable was detected in PATH."
- After ImageMagick install, placeholder keys -> exit 1: **1 failed, 29 passed**. Failure: `tests/test_utils.py::test_choose_random_song_returns_selected_mp3` — `assert '/tmp/.../Songs/b.mp3' == '/tmp/.../Songs/a.mp3'`. Cause: test assumes `Path.iterdir()` returns `a.mp3` before `b.mp3`; on this ext4 box order is `['b.mp3', 'a.mp3', 'notes.txt']`. Failed 5/5 repeat runs.
- Fix (test only, 1 line): monkeypatched `random.choice` returns `sorted(songs)[0]` instead of `songs[0]`.
- After fix: `uv run pytest` -> exit 0, **30 passed, 1 warning** (3 repeat runs identical). Reliability improvement; no runtime behaviour change.

## 3. End-to-end via DB queue (API -> Postgres -> worker -> pipeline)

Setup: `.env` (gitignored) with `DATABASE_URL=postgresql+psycopg://moneyprinter:moneyprinter@localhost:5432/moneyprinter` and placeholder keys; `uv run python Backend/main.py`; `uv run python Backend/worker.py`.

- `GET /api/models` -> `{"status":"success","models":["llama3.1:8b"],"default":"llama3.1:8b"}` (after model import).
- `POST /api/generate` `{}` -> HTTP 400 `{"status":"error","message":"videoSubject is required."}`.
- Job 1 `e3a4aa46-becf-4feb-9ce4-44ca1837a6fc` (before model import): queued -> running -> **failed**, "Ollama model 'llama3.1:8b' is not installed. Available models: none." 2.32 s.
- Job 2 `aa06e24f-f0dd-4083-a04b-eefa721563aa`, subject "3 signs your ducted air conditioner needs a service before summer", voice `en_au_002`, 1 paragraph: created 15:46:51.7, started 15:46:52.1, completed 15:47:21.1 AEST = **29.43 s**, **failed**: "No videos found to download." Worker log shows 2 successful Ollama `/api/chat` calls (script + search terms); Pexels returned HTTP 401 for the placeholder key.
- Result: **no finished .mp4 from the queue.** Blocker = missing `PEXELS_API_KEY`.

### Closest runnable proof (partial, NOT the queue E2E)
Script reproduced directly via `gpt.generate_script` (54.1 s) + `gpt.get_search_terms` (10.2 s). Local Ollama tokens: script prompt 294 / output 306; terms prompt 286 / output 46 = **932 tokens**, $0.
Then the remaining pipeline stages were run with the repo's own functions (`tiktokvoice.tts`, `video.generate_subtitles`, `video.combine_videos`, `video.generate_video`) using 5 synthetic ffmpeg colour clips instead of Pexels footage:
- Output `/workspace/mp1-b0/partial/partial_render_output.mp4`: H.264 1080x1920 + AAC, duration 25.70 s, 781,677 bytes; mean volume -22.2 dB; subtitle burn-in verified on extracted frame ("CONDITIONER").
- Elapsed 147.4 s for the partial render (plus ~64 s LLM time).

### Cost baseline (partial)
- External API cost: $0.00 (Ollama local; TikTok TTS via free third-party endpoint; Pexels free tier).
- Time: ~29 s to fail at footage stage; partial render ~2.5 min; estimated full asset ~3-4 min on this CPU-only box (estimate, not measured).

### Commands to finish the real E2E (Nathan / any machine with the key)
```bash
git checkout battle/b0-audit && uv sync --group dev
cp .env.example .env   # set PEXELS_API_KEY=<real key>; TIKTOK_SESSION_ID=<any non-empty value>
# DB: docker compose up -d postgres   OR native Postgres with DATABASE_URL set
ollama serve & ollama pull llama3.1:8b
uv run python Backend/main.py &      # terminal 1
uv run python Backend/worker.py &    # terminal 2
curl -X POST http://localhost:8080/api/generate -H 'Content-Type: application/json' \
  -d '{"videoSubject":"3 signs your ducted air conditioner needs a service before summer","aiModel":"llama3.1:8b","voice":"en_au_002","paragraphNumber":1,"customPrompt":""}'
curl http://localhost:8080/api/jobs/<jobId>
curl "http://localhost:8080/api/jobs/<jobId>/events?after=0"
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of default=nw=1 output.mp4
```

## 4. Niche slate (ranked by monetisable intent)

Intent proxy: Australian Google Ads CPC by service (Uprise Digital 2026 study of 300 service keywords: trades median CPC $22.68, solar $17.40) — https://uprisedigital.com.au/blog/google-ads-cost-australia/

### #1 AU home services: aircon / electrical / plumbing maintenance (Shorts for homeowners + done-for-you content for tradies)
- Numbers: aircon install CPC median $19.86, electrician $22.69, plumber $31.74, emergency plumber $49.54 (Uprise, above). Ducted AC service $200-$450, split service $120-$250 (https://ntdesigns.com.au/home-maintenance/air-conditioning-service-cost-australia/). Electrician $80-$100/hr + $80-$130 service fee; ducted AC install $3,000-$4,000 (https://hipages.com.au/discover/how-much-does-an-electrician-cost). Tradies pay hipages $139-$649/month + GST for leads (https://kingtradie.com/hipages-review/) — evidence of service demand/budget for marketing.
- Target viewer: AU homeowners (esp. QLD/NSW pre-summer), renters' landlords.
- Problem: when to service/repair, what it costs, how to avoid breakdowns.
- Revenue path: (a) done-for-you Shorts for local tradies (rung 4, needs approval); (b) affiliate links to filters/thermostats/tools; (c) later YPP.
- Compliance risk: medium — templated stock-footage Shorts risk YouTube "inauthentic/repetitive content" demonetisation (https://support.google.com/youtube/answer/1311392); affiliate disclosure required; don't give unsafe DIY electrical advice.
- First 5 topics: 1) 3 signs your ducted aircon needs a service before summer; 2) What a ducted AC service costs in Australia; 3) Dirty AC filter vs low refrigerant: how to tell; 4) Why your power bill jumps in summer (AC edition); 5) Switchboard warning signs that need a licensed electrician.

### #2 Solar + home batteries (high-ticket, deadline-driven)
- Numbers: solar median CPC $17.40; solar installer $20.76; solar battery $15.07 (Uprise). 10 kWh battery $6,848-$9,848 installed after $2,652 federal discount (Dec 2026); discount drops to $2,223 from 1 Jan 2027 (https://solarscorecard.com.au/solar-battery-guide/10kwh/). Federal program ~30% upfront discount (https://www.dcceew.gov.au/energy/programs/cheaper-home-batteries).
- Target viewer: AU solar owners / prospective buyers watching bills.
- Problem: is a battery worth it, rebate changes, sizing.
- Revenue path: lead-gen/DFY content for installers; affiliate not natural; YPP later.
- Compliance risk: medium-high — rebate figures change (dates above), accuracy and "financial advice" risk; reused-content risk.
- First 5 topics: 1) Battery discount drops on 1 Jan 2027: what changes; 2) 10 kWh battery price after rebate explained; 3) Is a home battery worth it if you already have solar?; 4) Battery size guide: 5 vs 10 vs 13.5 kWh; 5) Questions to ask a solar battery installer.

### #3 DIY tools & home improvement (affiliate-first)
- Numbers: Amazon.com.au Associates historically paid 10.00% on "Home, Kitchen & Kitchen Appliances, Home Improvement & Tools" (official schedule archived 2021-03-02: http://web.archive.org/web/20210302174120/https://affiliate-program.amazon.com.au/help/operating/schedule/); a Nov 2026 guide says AU rates historically ~1%-12% and "Amazon cut Associates rates in several categories across its programs in 2026" (https://reverbico.com/blog/amazon-associates-australia/) — current AU category rates unverified (official page returned 403). Retail/e-commerce CPC AUD $2.05 vs home services AUD $9.95 (https://www.rockingweb.com.au/average-cost-per-click-google-ads-industry). Bunnings has no public affiliate program (https://reverbico.com/blog/bunnings-affiliate-program/).
- Target viewer: AU DIYers, new homeowners.
- Problem: which tool/product to buy for a job.
- Revenue path: Amazon AU / Commission Factory affiliate links in descriptions + pinned comments.
- Compliance risk: medium — product claims, affiliate disclosure, stock footage reuse.
- First 5 topics: 1) 3 tools every new homeowner should own; 2) Drill vs impact driver; 3) Best way to hang shelves in plasterboard; 4) Garden tool maintenance basics; 5) Budget tool kit under $200 (verify prices at publish).

Other priced benchmarks gathered: lawn mowing medium lawn ~$100/visit (https://jimsmowing.com.au/2026/11/how-much-does-lawn-mowing-cost-australia); full car detail $200-$500 (https://www.madincgroup.com.au/car-detailing-cost-australia-2026/).
YPP threshold: 1,000 subs + 10M qualified Shorts views/90 days (https://support.google.com/youtube/answer/72851).

## 5. Monetisation readiness checklist (internal proof -> first public post + first affiliate link)

| Item | Where it goes | Free/paid | Status |
|---|---|---|---|
| `PEXELS_API_KEY` | `.env` | Free (Pexels API) | MISSING — blocks E2E |
| `TIKTOK_SESSION_ID` | `.env` | Free (TikTok cookie) | placeholder; required non-empty at startup only |
| `IMAGEMAGICK_BINARY` | `.env` or PATH | Free | installed on box |
| `OLLAMA_BASE_URL`, `OLLAMA_MODEL` | `.env` | Free/local | set; model imported |
| `ASSEMBLY_AI_API_KEY` | `.env` | Optional (paid/free tier); local subtitles used when empty | not needed |
| `DATABASE_URL` (+ `POSTGRES_*`) | `.env` / compose | Free (self-hosted) | Postgres 17 local |
| FFmpeg, ImageMagick | system | Free | installed |
| YouTube channel (brand account) | platform | Free | none — Nathan approval |
| Google Cloud project + YouTube Data API v3 + OAuth client `client_secret.json` | `Backend/client_secret.json` (gitignored); token saved as `Backend/<script>-oauth2.json` | Free (quota) | none |
| Approval to post publicly | Orchestrator/Nathan | — | B0 = no posting; approve-first for first 10 posts/channel |
| TikTok / Instagram accounts (cross-post rung 3) | platform | Free | none |
| Amazon Associates Australia account + tracking ID (tag in links) | affiliate links in description/pinned comment | Free | none |
| Commission Factory publisher account | affiliate links | Free to join | none |
| Affiliate disclosure text (e.g. "affiliate link") + `bot_id=MP1` tag | description / pinned comment | Free | to draft |
| Background music with licence (if `useMusic`) | `Songs/` | Free only if licensed | none |
| Done-for-you service offer / outreach | — | — | needs Nathan/Orchestrator approval |

## 6. Experiment backlog (ranked by expected AUD impact/week)

| # | Hypothesis | Cost | Done-definition | Kill-rule |
|---|---|---|---|---|
| E1 | With a Pexels key the queue produces a finished mp4 at $0 external | $0 + ~5k tokens | job `completed`, `output.mp4` 1080x1920 with audio, wall time + cost/asset logged | kill/pivot if 3 failed jobs with same error |
| E2 | Home-services niche (aircon) gives higher monetisable intent than DIY tools | $0 + ~10k tokens | 5 scripts + metadata per niche, affiliate/DFY angle scored; internal only | kill if scripts fail originality/compliance check |
| E3 | Originality upgrades (own voiceover/b-roll, varied templates) reduce inauthentic-content risk | $0 + ~10k tokens | checklist per video; 5 videos pass manual review | kill if >2 of 5 judged templated |
| E4 | A DFY Shorts offer for local tradies can earn first AUD (rung 4) | $0 + ~10k tokens; outreach only after approval | offer sheet + price anchored to hipages $139-$649/mo; approval requested | kill if no approval or no interest after approved outreach window |
| E5 | Affiliate links with disclosure + bot_id=MP1 tracking produce measurable clicks | $0 + ~5k tokens | first public post approved, links tagged, clicks logged in REVENUE_LOG | kill if 0 clicks after 10 approved posts |

## 7. Observations (not changed in B0)
- Tests abort at collection when `.env` has empty keys because `main.py` calls `check_env_vars()` at import; tests set defaults with `setdefault`, which does not override empty values loaded from `.env`.
- `Backend/pipeline.py` ends with `pkill -f ffmpeg`, which can kill unrelated ffmpeg processes on shared hosts.
