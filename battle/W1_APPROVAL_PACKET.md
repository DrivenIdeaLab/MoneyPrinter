# Battle 1 (Week 1) Exact-Version Approval Packet (v2 — Neural AU Voice + Polish) — Aussie Home Upkeep (MP1)

- **Bot:** MP1 (`Aussie Home Upkeep`, `@AussieHomeUpkeep`, `https://www.youtube.com/@AussieHomeUpkeep`)
- **Date:** 2026-12-19 (AEST)
- **Branch / PR:** `battle/w1-aussie-home-upkeep` — https://github.com/DrivenIdeaLab/MoneyPrinter/pull/2
- **External Spend:** $0.00 AUD (local Ollama `llama3.1:8b`, free Pixabay Video API, free Microsoft Edge Neural TTS `en-AU-WilliamNeural`, local FFmpeg/MoviePy/Pillow rendering)
- **Affiliate Tracking ID:** `mp1-home-22` (Amazon Associates Australia — applied with exact required disclosure on Shorts #1 and #2; Short #3 kept purely safety-focused)
- **Upload Status:** **NOT UPLOADED** — Approve-First Gate active (first 10 posts require Nathan's exact-version approval before public upload). Target initial visibility: `private`.

---

## 1. v2 Upgrade Summary (Addressing Nathan's 3/10 Voice & Polish Feedback)

| Area | Before (v1 — 3/10) | After (v2 — Re-Rendered) |
|---|---|---|
| **TTS Engine & Voice** | Robotic TikTok TTS (`en_au_002`), sentence-by-sentence concatenation with choppy pauses | Microsoft Edge Neural TTS (`edge-tts`, **`en-AU-WilliamNeural`**, `rate="+7%"`) synthesized in a single continuous pass with automatic TikTok fallback (`Backend/tts_engine.py`) |
| **Caption Sync** | Approximate sentence-level SRT equalized by character count | Exact millisecond **`WordBoundary`** timestamps from `edge-tts` shifted by exact trimmed leading-silence delta (`0.149s–0.156s`) into crisp 2–4 word safe-zone cues |
| **Audio Levels** | `mean=-21.1 dB`, `max=-3.8 dB` | `silenceremove` + `loudnorm=I=-15:TP=-2.0:LRA=9` -> consistent `mean=-18.7 to -18.8 dB`, `max=-5.1 to -5.2 dB`, **`dead_silence_at_0s=false`** on all 3 Shorts, zero clipping |
| **Script Pacing & Loops** | Shorts #2/#3 repeated the entire opening sentence awkwardly at the end (38–43s) | Tighter natural AU scripts (**28.9–40.3s**), brisk **2.8s** visual cuts, and seamless grammatical loop closers (`"And that is why."`, `"Because."`) |
| **Monetisation Readiness** | No affiliate links | Relevant Amazon.com.au search links tagged `tag=mp1-home-22` on Shorts #1 & #2 with exact Amazon Associates disclosure in Description & Pinned Comment |
| **Unit Tests** | 45 passing | **50 passing** (+5 new `tests/test_tts_engine.py` tests + affiliate disclosure assertions) |

---

## 2. Short #1 — Aircon Maintenance (`aircon-ducted-service`)

- **File path:** `/workspace/MoneyPrinter/output/w1-aussie-home-upkeep/short-01-ducted-ac-service-au.mp4`
- **SHA-256:** `f6e9c4726ab9518a23a2a6b0afc2add31fd420a923fd3be5150c000ac4dbf981`
- **Technical (`ffprobe` + `volumedetect` + `silencedetect`):** `1080x1920` (9:16), `h264` @ 30 fps, `aac` 44100 Hz, duration `33.20s`, size `12.98 MB`, bitrate `3280 kbps`, audio `mean=-18.8 dB`, `max=-5.2 dB`, `dead_silence_at_0s=false` (trimmed `0.156s` leading silence), `silence_events=10` (natural speech pauses >=0.35s)
- **TTS & Captions:** `edge-tts` / `en-AU-WilliamNeural` (`rate="+7%"`), 104 `WordBoundary` timings synced to SRT
- **Render metrics:** Wall-clock `312.36s` (5.21 min), local Ollama `374 + 131 = 505` tokens ($0.00), 5 distinct Pixabay clips (2.8s cuts)
- **Visual frame check (`0.5s`, `16.6s`, `31.7s`):** Verified via image inspection — AC remote control (21°C -> 24°C) on start/mid, cooling fan on end, all overlays strictly inside safe zones (`y 384..1440`, `x 60..930`), zero watermarks.
- **Visibility:** `private` (awaiting exact-version approval)

**Exact Title (53 chars <= 60):**
```
3 Signs Your Ducted Aircon Needs a Service (AU Costs)
```

**Exact Description:**
```
Three quick checks before summer hits: weak airflow between rooms, musty smells or unusual rattling, and sudden power bill spikes. Typical Australian service costs sit around $200-$450 for ducted systems and $120-$250 for split systems.

Aircon filter cleaning kits on Amazon AU: https://www.amazon.com.au/s?k=air+conditioner+filter+cleaning+kit&tag=mp1-home-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

General info only. Use a licensed HVAC tech for repairs.

#AussieHomeUpkeep #AirconMaintenance #HomeMaintenanceAU #DuctedAircon #Shorts
```

**Exact Hashtags:** `#AussieHomeUpkeep #AirconMaintenance #HomeMaintenanceAU #DuctedAircon #Shorts`

**Exact Pinned Comment:**
```
When did you last clean your return-air filter? Drop your system type (ducted or split) and state below so we can cover your setup next.

Aircon filter cleaning kits on Amazon AU: https://www.amazon.com.au/s?k=air+conditioner+filter+cleaning+kit&tag=mp1-home-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
```

**Cited Sources:**
- `https://ntdesigns.com.au/home-maintenance/air-conditioning-service-cost-australia/`
- `https://hipages.com.au/discover/how-much-does-an-electrician-cost`

| Gate | Status | Notes / Required Fix |
|---|---|---|
| Technical | PASS | `1080x1920` H.264/AAC MP4, 33.20s, neural AU voice `en-AU-WilliamNeural`, `mean=-18.8 dB / max=-5.2 dB`, `dead_silence_at_0s=false`, zero watermarks, safe-zone verified |
| Originality & Policy | PASS | Cited AU figures ($200-$450 ducted, $120-$250 split) + 3-point checklist + structured callout cards; 5 distinct Pixabay clips; seamless loop; zero scraping |
| Disclosures | PASS | Exact Amazon Associates AU disclosure + `tag=mp1-home-22` in Description & Pinned Comment (no fabricated prices/ratings/ASINs); plain-English licensed HVAC tech disclaimer on-screen & in description |
| Metadata | PASS | Title 53 chars (<=60), accurate payoff, 5 relevant hashtags, visibility locked to `private` |
| Approval Lock | PENDING APPROVAL | Exact v2 hash `f6e9c472...` + metadata awaiting Nathan's explicit approval before upload |

---

## 3. Short #2 — Plumbing Maintenance (`plumbing-hot-water-leak`)

- **File path:** `/workspace/MoneyPrinter/output/w1-aussie-home-upkeep/short-02-hot-water-plumbing-check-au.mp4`
- **SHA-256:** `cca8e846abd1ddb413b42e17b17d6bd86c84ef8deccf896f3502681285554b2a`
- **Technical (`ffprobe` + `volumedetect` + `silencedetect`):** `1080x1920` (9:16), `h264` @ 30 fps, `aac` 44100 Hz, duration `28.87s`, size `8.55 MB`, bitrate `2485 kbps`, audio `mean=-18.7 dB`, `max=-5.1 dB`, `dead_silence_at_0s=false` (trimmed `0.149s` leading silence), `silence_events=8`
- **TTS & Captions:** `edge-tts` / `en-AU-WilliamNeural` (`rate="+7%"`), 101 `WordBoundary` timings synced to SRT
- **Render metrics:** Wall-clock `237.26s` (3.95 min), local Ollama `435 + 121 = 556` tokens ($0.00), 5 distinct Pixabay clips (2.8s cuts)
- **Visual frame check (`0.5s`, `14.4s`, `27.4s`):** Verified via image inspection — running kitchen tap/water on start/mid, wrench & hardware repair on end, all overlays strictly inside safe zones, zero watermarks.
- **Visibility:** `private` (awaiting exact-version approval)

**Exact Title (56 chars <= 60):**
```
3 Quick Plumbing Checks Before an Emergency Callout (AU)
```

**Exact Description:**
```
Catch small leaks during business hours: inspect your hot water relief valve for constant dripping, check your water meter with all taps off, and locate your mains shut-off tap. Small AU leak repairs run $80-$150 vs $150-$350 after-hours callouts plus $180-$350/hr.

Smart water leak detector alarms on Amazon AU: https://www.amazon.com.au/s?k=water+leak+detector+alarm&tag=mp1-home-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

General info only. Use a licensed AU plumber for repairs.

#AussieHomeUpkeep #PlumbingTipsAU #HomeMaintenanceAU #HotWaterSystem #Shorts
```

**Exact Hashtags:** `#AussieHomeUpkeep #PlumbingTipsAU #HomeMaintenanceAU #HotWaterSystem #Shorts`

**Exact Pinned Comment:**
```
Do you know where your mains water shut-off tap is right now? Test turning it smoothly today so you are never scrambling during a burst pipe.

Smart water leak detector alarms on Amazon AU: https://www.amazon.com.au/s?k=water+leak+detector+alarm&tag=mp1-home-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
```

**Cited Source:**
- `https://hipages.com.au/article/how_much_does_a_plumber_cost`

| Gate | Status | Notes / Required Fix |
|---|---|---|
| Technical | PASS | `1080x1920` H.264/AAC MP4, 28.87s, neural AU voice `en-AU-WilliamNeural`, `mean=-18.7 dB / max=-5.1 dB`, `dead_silence_at_0s=false`, zero watermarks, safe-zone verified |
| Originality & Policy | PASS | Cited 2026 hipages AU figures ($80-$150 small leak, $150-$350 + $180-$350/hr after-hours) + 3 safe visual checks; 5 distinct Pixabay clips; seamless loop; zero scraping |
| Disclosures | PASS | Exact Amazon Associates AU disclosure + `tag=mp1-home-22` in Description & Pinned Comment (no fabricated prices/ratings/ASINs); plain-English licensed AU plumber disclaimer on-screen & in description |
| Metadata | PASS | Title 56 chars (<=60), accurate payoff, 5 relevant hashtags, visibility locked to `private` |
| Approval Lock | PENDING APPROVAL | Exact v2 hash `cca8e846...` + metadata awaiting Nathan's explicit approval before upload |

---

## 4. Short #3 — Home Electrical Maintenance (`electrical-switchboard-safety`)

- **File path:** `/workspace/MoneyPrinter/output/w1-aussie-home-upkeep/short-03-switchboard-safety-check-au.mp4`
- **SHA-256:** `c84cfe58133a77375d61fd058fd2d01d7c61a85647f44b20743de95f5a6bedb9`
- **Technical (`ffprobe` + `volumedetect` + `silencedetect`):** `1080x1920` (9:16), `h264` @ 30 fps, `aac` 44100 Hz, duration `40.30s`, size `12.11 MB`, bitrate `2520 kbps`, audio `mean=-18.8 dB`, `max=-5.1 dB`, `dead_silence_at_0s=false` (trimmed `0.155s` leading silence), `silence_events=13`
- **TTS & Captions:** `edge-tts` / `en-AU-WilliamNeural` (`rate="+7%"`), 117 `WordBoundary` timings synced to SRT
- **Render metrics:** Wall-clock `339.26s` (5.65 min), local Ollama `384 + 161 = 545` tokens ($0.00), 5 distinct Pixabay clips (2.8s cuts)
- **Visual frame check (`0.5s`, `20.1s`, `38.8s`):** Verified via image inspection — licensed electrician testing switchboard with multimeter on frame 1, power/wind grid mid, glowing incandescent light bulbs on end, all overlays strictly inside safe zones, zero watermarks.
- **Visibility:** `private` (awaiting exact-version approval)

**Exact Title (58 chars <= 60):**
```
3 Switchboard Warning Signs to Know (AU Electrician Guide)
```

**Exact Description:**
```
Three safe visual checks around your switchboard: test your safety switch 'T' button regularly, watch for repeated circuit tripping, and never ignore warmth, buzzing, or ceramic fuses. Typical AU electrician rates: $80-$130 service fee plus $80-$100/hr.

Never DIY electrical work in AU. Call a licensed electrician.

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
| Technical | PASS | `1080x1920` H.264/AAC MP4, 40.30s, neural AU voice `en-AU-WilliamNeural`, `mean=-18.8 dB / max=-5.1 dB`, `dead_silence_at_0s=false`, zero watermarks, safe-zone verified |
| Originality & Policy | PASS | Cited hipages AU sparky rates ($80-$130 callout + $80-$100/hr) + 3 safe visual checks; 5 distinct Pixabay clips; seamless loop; zero scraping |
| Disclosures | PASS | Purely safety-focused (no DIY electrical tools / no affiliate links); explicit illegal/dangerous DIY electrical warning & licensed electrician disclaimer on-screen, in description, and in pinned comment |
| Metadata | PASS | Title 58 chars (<=60), accurate payoff, 5 relevant hashtags, visibility locked to `private` |
| Approval Lock | PENDING APPROVAL | Exact v2 hash `c84cfe58...` + metadata awaiting Nathan's explicit approval before upload |
