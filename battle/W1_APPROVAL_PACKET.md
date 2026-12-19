# Battle 1 (Week 1) Exact-Version Approval Packet — Aussie Home Upkeep (MP1)

- **Bot:** MP1 (`Aussie Home Upkeep`, `@AussieHomeUpkeep`, `https://www.youtube.com/@AussieHomeUpkeep`)
- **Date:** 2026-12-19 (AEST)
- **Branch:** `battle/w1-aussie-home-upkeep`
- **External Spend:** $0.00 AUD (local Ollama `llama3.1:8b`, free Pixabay Video API, free TikTok AU TTS `en_au_002`, local FFmpeg/MoviePy/Pillow rendering)
- **Upload Status:** **NOT UPLOADED** — Approve-First Gate active (first 10 posts require Nathan's exact-version approval before public upload). Target initial visibility: `private`.

---

## 1. Engineering Changes & Allowed-Change Impact (Before / After)

| File | Axis | Before | After |
|---|---|---|---|
| `Backend/search.py` | Cut cost/asset + Improve throughput/reliability | Pexels-only; blocked on HTTP 401 (Pexels paused new API keys) -> 0% E2E render rate | Pixabay Video API native support + vertical/HD ranking + `exclude_urls` deduplication + automatic Pexels/Pixabay fallback -> 100% E2E render rate (3/3 Shorts, 15 distinct clips) at **$0.00 AUD** |
| `Backend/utils.py` | Improve throughput/reliability | `check_env_vars()` hard-required `PEXELS_API_KEY` | Accepts either `PEXELS_API_KEY` or `PIXABAY_API_KEY` alongside `TIKTOK_SESSION_ID` |
| `Backend/video.py` | Lower compliance risk + Improve retention | Raw ImageMagick `TextClip` (`font_size=100`, `top=80` overlapping YouTube Shorts top 20% UI), no structured callouts, no silence trim | Pillow RGBA cards clamped strictly inside safe zone (`y` in `384..1440`, `x` in `60..930` on `1080x1920`), frame-1 hook banner, checklist/cost callouts, licensed-tradie disclaimer strip, leading-silence trim + peak limiter (`max -3.7 to -4.1 dB`) |
| `Backend/templates/au_home_services.py` | Lower compliance risk + Raise verified revenue potential | Generic prompt only | Versioned AU Home Services templates (`aircon`, `plumbing`, `electrical`) grounded in cited AU cost sources with anti-slop checklists and licensed-tradie disclaimers |
| `tests/` | Improve reliability | 30 passing tests | **45 passing tests** (+15 unit tests covering Pixabay API, provider fallback, `check_env_vars`, AU templates, safe-zone clamping) |

---

## 2. Short #1 — Aircon Maintenance (`aircon-ducted-service`)

- **File path:** `/workspace/MoneyPrinter/output/w1-aussie-home-upkeep/short-01-ducted-ac-service-au.mp4`
- **SHA-256:** `1290a3d9dae3d48834dd5353dc5119f0a63c1e012d136ba10122e473274ba164`
- **Technical (`ffprobe` + `volumedetect`):** `1080x1920` (9:16), `h264` @ 30 fps, `aac` 44100 Hz, duration `30.00s`, size `7.94 MB`, bitrate `2220 kbps`, audio `mean=-21.1 dB`, `max=-3.8 dB` (no clipping, no dead silence at 0.0s)
- **Render metrics:** Wall-clock `338.73s` (5.65 min), local Ollama `370 + 100 = 470` tokens ($0.00), 5 distinct Pixabay clips
- **Visual frame check (`0.5s`, `15.0s`, `28.5s`):** Verified via image inspection — immediate AC remote control visual on frame 1, amber hook banner + dark checklist/teal cost cards + yellow captions + disclaimer pill strictly inside safe zone, zero watermarks.
- **Visibility:** `private` (awaiting exact-version approval)

**Exact Title (53 chars <= 60):**
```
3 Signs Your Ducted Aircon Needs a Service (AU Costs)
```

**Exact Description:**
```
Three quick checks before summer hits: weak airflow, musty smells or unusual noise, and sudden power bill spikes. Typical Australian service costs sit around $200-$450 for ducted systems and $120-$250 for split systems.

General information only for Australian homeowners. Always use a licensed HVAC technician or licensed electrician for repairs, refrigerant handling, or electrical work.

#AussieHomeUpkeep #AirconMaintenance #HomeMaintenanceAU #DuctedAircon #Shorts
```

**Exact Hashtags:** `#AussieHomeUpkeep #AirconMaintenance #HomeMaintenanceAU #DuctedAircon #Shorts`

**Exact Pinned Comment:**
```
When did you last clean your return-air filter? Drop your system type (ducted or split) and state below so we can cover your setup next.
```

**Cited Sources:**
- `https://ntdesigns.com.au/home-maintenance/air-conditioning-service-cost-australia/`
- `https://hipages.com.au/discover/how-much-does-an-electrician-cost`

| Gate | Status | Notes / Required Fix |
|---|---|---|
| Technical | PASS | `1080x1920` H.264/AAC MP4, 30.00s, clean audio (`max -3.8 dB`), zero watermarks, all overlays inside safe zone (`y 384..1440`, `x 60..930`) |
| Originality & Policy | PASS | Concrete AU figures ($200-$450 ducted, $120-$250 split) + 3-point checklist + structured callout cards; 5 distinct Pixabay clips; zero scraping; TTS voiceover (flag synthetic-media checkbox only if realistic human likeness/voice could mislead — standard TTS narrator) |
| Disclosures | PASS | Plain-English licensed HVAC tech disclaimer on-screen and in description; no affiliate links in this Short |
| Metadata | PASS | Title 53 chars (<=60), accurate payoff, 5 relevant hashtags, visibility locked to `private` |
| Approval Lock | PENDING APPROVAL | Exact file hash `1290a3d9...` + metadata awaiting Nathan's explicit approval before upload |

---

## 3. Short #2 — Plumbing Maintenance (`plumbing-hot-water-leak`)

- **File path:** `/workspace/MoneyPrinter/output/w1-aussie-home-upkeep/short-02-hot-water-plumbing-check-au.mp4`
- **SHA-256:** `09f83b3e6de0dd5b3b43575d0c9719b33b15eb963015d2a1c157330954125c1d`
- **Technical (`ffprobe` + `volumedetect`):** `1080x1920` (9:16), `h264` @ 30 fps, `aac` 44100 Hz, duration `38.20s`, size `12.46 MB`, bitrate `2737 kbps`, audio `mean=-21.4 dB`, `max=-4.1 dB` (no clipping, no dead silence at 0.0s)
- **Render metrics:** Wall-clock `318.24s` (5.30 min), local Ollama `432 + 128 = 560` tokens ($0.00), 5 distinct Pixabay clips
- **Visual frame check (`0.5s`, `19.1s`, `36.7s`):** Verified via image inspection — immediate running tap/sink visual on frame 1, hook banner + checklist/cost cards + yellow captions + disclaimer pill strictly inside safe zone, zero watermarks.
- **Visibility:** `private` (awaiting exact-version approval)

**Exact Title (56 chars <= 60):**
```
3 Quick Plumbing Checks Before an Emergency Callout (AU)
```

**Exact Description:**
```
Catch small leaks during business hours: inspect your hot water relief valve for constant dripping, check your water meter with all taps off, and locate your mains shut-off tap. Small AU leak repairs run $80-$150 vs $150-$350 after-hours callouts plus $180-$350/hr.

General information only for Australian homeowners. Always use a licensed Australian plumber for regulated plumbing, hot water, or gas work.

#AussieHomeUpkeep #PlumbingTipsAU #HomeMaintenanceAU #HotWaterSystem #Shorts
```

**Exact Hashtags:** `#AussieHomeUpkeep #PlumbingTipsAU #HomeMaintenanceAU #HotWaterSystem #Shorts`

**Exact Pinned Comment:**
```
Do you know where your mains water shut-off tap is right now? Test turning it smoothly today so you are never scrambling during a burst pipe.
```

**Cited Source:**
- `https://hipages.com.au/article/how_much_does_a_plumber_cost`

| Gate | Status | Notes / Required Fix |
|---|---|---|
| Technical | PASS | `1080x1920` H.264/AAC MP4, 38.20s, clean audio (`max -4.1 dB`), zero watermarks, all overlays inside safe zone (`y 384..1440`, `x 60..930`) |
| Originality & Policy | PASS | Concrete 2026 AU figures ($80-$150 small leak, $150-$350 + $180-$350/hr after-hours) + 3 safe visual checks; 5 distinct Pixabay clips (zero overlap with Short #1); zero scraping |
| Disclosures | PASS | Plain-English licensed AU plumber disclaimer on-screen and in description; no affiliate links in this Short |
| Metadata | PASS | Title 56 chars (<=60), accurate payoff, 5 relevant hashtags, visibility locked to `private` |
| Approval Lock | PENDING APPROVAL | Exact file hash `09f83b3e...` + metadata awaiting Nathan's explicit approval before upload |

---

## 4. Short #3 — Home Electrical Maintenance (`electrical-switchboard-safety`)

- **File path:** `/workspace/MoneyPrinter/output/w1-aussie-home-upkeep/short-03-switchboard-safety-check-au.mp4`
- **SHA-256:** `d313aa11d1a6eeab710273cb5e07b5dd6fe6994d9dc973e52c5d161b616393b6`
- **Technical (`ffprobe` + `volumedetect`):** `1080x1920` (9:16), `h264` @ 30 fps, `aac` 44100 Hz, duration `43.33s`, size `12.65 MB`, bitrate `2450 kbps`, audio `mean=-20.8 dB`, `max=-3.7 dB` (no clipping, no dead silence at 0.0s)
- **Render metrics:** Wall-clock `339.88s` (5.66 min), local Ollama `380 + 144 = 524` tokens ($0.00), 5 distinct Pixabay clips
- **Visual frame check (`0.5s`, `21.7s`, `41.8s`):** Verified via image inspection (re-rendered after catching off-topic wave clip on first pass) — immediate licensed electrician testing switchboard with multimeter on frame 1, electrical wiring visuals mid/end, all cards/captions/disclaimer strictly inside safe zone, zero watermarks.
- **Visibility:** `private` (awaiting exact-version approval)

**Exact Title (58 chars <= 60):**
```
3 Switchboard Warning Signs to Know (AU Electrician Guide)
```

**Exact Description:**
```
Three safe visual checks around your switchboard: test your safety switch 'T' button regularly, watch for repeated circuit tripping, and never ignore warmth, buzzing, or ceramic fuses. Typical AU electrician rates: $80-$130 service fee plus $80-$100/hr.

Safety notice: DIY electrical work is illegal and dangerous in Australia. Never open switchboard covers or touch wiring—always book a licensed Australian electrician.

#AussieHomeUpkeep #ElectricalSafetyAU #HomeMaintenanceAU #SwitchboardCheck #Shorts
```

**Exact Hashtags:** `#AussieHomeUpkeep #ElectricalSafetyAU #HomeMaintenanceAU #SwitchboardCheck #Shorts`

**Exact Pinned Comment:**
```
Have you pressed the 'T' test button on your safety switches in the last 3 months? Never open a switchboard cover yourself—always book a licensed Australian electrician.
```

**Cited Source:**
- `https://hipages.com.au/discover/how-much-does-an-electrician-cost`

| Gate | Status | Notes / Required Fix |
|---|---|---|
| Technical | PASS | `1080x1920` H.264/AAC MP4, 43.33s, clean audio (`max -3.7 dB`), zero watermarks, all overlays inside safe zone (`y 384..1440`, `x 60..930`) |
| Originality & Policy | PASS | Concrete AU sparky rates ($80-$130 callout + $80-$100/hr) + 3 safe visual checks; 5 distinct electrical Pixabay clips (zero overlap with Shorts #1-#2); zero scraping |
| Disclosures | PASS | Explicit illegal/dangerous DIY electrical warning + licensed Australian electrician disclaimer on-screen, in description, and in pinned comment; no affiliate links |
| Metadata | PASS | Title 58 chars (<=60), accurate payoff, 5 relevant hashtags, visibility locked to `private` |
| Approval Lock | PENDING APPROVAL | Exact file hash `d313aa11...` + metadata awaiting Nathan's explicit approval before upload |
