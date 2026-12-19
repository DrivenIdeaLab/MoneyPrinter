# Week 1 Batch 2 — Exact-Version Approval Packet (MP1 / Aussie Home Upkeep)

- **Channel:** `Aussie Home Upkeep` (`@AussieHomeUpkeep`, `https://www.youtube.com/@AussieHomeUpkeep`)
- **Batch:** Week 1 Batch 2 (Posts 4–6 of 10 under Approve-First Gate)
- **Visibility Lock:** `private` — **ZERO public uploads performed.** All 3 Shorts are held locally awaiting Nathan's exact-version approval.
- **External Spend:** **$0.00 AUD**
- **Amazon AU Tracking ID:** `mp1-home-22` (active on Shorts #4 & #5 with mandatory plain-English disclosure; omitted on safety-only Short #6)

---

## 1. Open-Source R&D Summary (License-Audited, $0 Spend)

| Upstream Repo | URL | License | Concrete Patterns Adopted / Adapted | Skipped |
|---|---|---|---|---|
| `office233/MoneyPrinterPro` | https://github.com/office233/MoneyPrinterPro | **MIT** | Automated `publish-guard` quality-threshold gating (`Backend/qc.py`) blocking renders that fail technical/audio/transcript/safe-zone thresholds; structured shot pacing & motion variety (`Backend/visuals.py`). | Next.js web UI and paid Gemini / VEO 3.1 APIs ($0 spend guardrail). |
| `harry0703/MoneyPrinterTurbo` | https://github.com/harry0703/MoneyPrinterTurbo | **MIT** | Lazy-loaded local `faster-whisper` CPU speech-to-text verification (`Backend/qc.py`, `base.en` `float32`); FFmpeg-native clip prep, transitions, and subtitle burn-in (`Backend/visuals.py`). | Paid third-party video/music API providers (`elevenlabs_music`, `useapi`, etc.). |
| `RayVentura/ShortGPT` | https://github.com/RayVentura/ShortGPT | **MIT** | Z-ordered declarative visual layer stack (motion clips -> gradient scrim -> safe-zone hook/tip cards -> progress bar -> disclaimer -> kinetic captions). | Frame-by-frame Python MoviePy `CompositeVideoClip` loops (replaced with pure FFmpeg filtergraph). |

### Before vs. After Pipeline Upgrades (Batch 1 v2 -> Batch 2)

| Dimension | Batch 1 v2 (Baseline) | Batch 2 (Upgraded) | Measured Impact |
|---|---|---|---|
| **Compositor & Speed** | MoviePy Python frame loop | Pure FFmpeg filtergraph (`Backend/visuals.py`) | **4.94 min/asset -> 0.53 min/asset** (avg **31.91s** vs 296.3s: **9.3× faster / -89.2% CPU time**) |
| **Captions** | Static white SRT burn-in | Kinetic word-highlighted ASS (`Backend/captions.py`, gold active word `#FFD412` from `edge-tts` `WordBoundary` ms timings) | Broadcast-grade word-level readability strictly inside Shorts safe zones (`x=60..930`, `y<=1322`) |
| **Motion & Pacing** | Static cropped clips, hard cuts | Alternating Ken Burns pan/tilt motion + 0.25s `xfade` transitions + 6 distinct `video_type=film` clips/Short + animated safe-zone progress bar | Dynamic visual change every ~3–4.5s, zero black frame 1, zero off-topic cartoons/animations |
| **Dialog & Voice** | `en-AU-WilliamNeural` (+7%) | `en-AU-WilliamNeural` (+8%, `+1Hz` pitch prosody), crisp digits, sharper 0–3s AU hooks, tighter single-word loop bridges | Higher energy, cleaner AU cadence, 90.5%–93.1% Whisper accuracy |
| **Automated QC** | Manual ffprobe check | Automated Publish-Guard (`Backend/qc.py`): `ffprobe` + `volumedetect`/`silencedetect` + local `faster-whisper base.en` + SHA-256 + 3-frame export | Catches audio, transcript, codec, or safe-zone defects automatically at $0 |

---

## 2. Batch 2 Shorts — Exact-Version Approval Details (`visibility: private`)

### Short #4 — Split System Aircon Thermostat & Filter Mistake (AU Summer)
- **File Path:** `/workspace/MoneyPrinter/output/w1b2-aussie-home-upkeep/short-04-split-ac-thermostat-au.mp4`
- **SHA-256:** `fc9729827b044430e1f688fb9fa2513456303dc19fc213f7bb3e79b568c4cbe7`
- **ffprobe:** `1080×1920`, `h264` / `aac`, `30 fps`, `29.0s`, `27,762,617 bytes` (`7.66 Mbps`)
- **Audio QC:** `mean_volume = -16.0 dB`, `max_volume = -2.2 dB`, `dead_silence_at_0s = false`
- **Whisper QC (`faster-whisper base.en`, local CPU, $0):** **92.2% word accuracy** (**95.6% token recall**)
  - *Transcript:* *"Cranking your split system down to 18 degrees does not cool your house any faster. It just hammers your summer power bill. According to energy.gov.au, setting your aircon between 25 and 27 degrees is the sweet spot. Every single degree higher can save 5 to 10% on cooling costs. Run a fan first for about 2 cents an hour, and wash your slide out mesh filters in warm soapy water. Four deep coil cleans are faults, book an ARC tick license tech, usually 120 to $250."*
- **Visual Frame Check (3/3 inspected):** Frame 1 (`0.5s`) real aircon remote close-up + `AU HOME CHECK: STOP SETTING AC TO 18°C` hook; Mid (`14.5s`) spinning ceiling fan + `TIP 2/4: EVERY +1°C SAVES 5-10%`; End (`28.2s`) Sydney skyline + `TIP 4/4: AU SPLIT CLEAN: $120-$250`. Zero overlap, zero watermarks.
- **Cited AU Sources:** `https://www.energy.gov.au/households/household-guides/seasonal-advice`, `https://airconprices.com.au/cost/cleaning`
- **Exact Title (55/60 chars):** `Your Split System Thermostat Is Costing You (AU Summer)`
- **Exact Description:**
```text
Setting your split system to 18°C won't cool your home faster—it just spikes your summer power bill. Australian Government guidance (energy.gov.au) recommends 25°C–27°C, where every degree higher can save 5–10% on cooling costs. Run a fan first (~2c/hr), wash slide-out mesh filters safely, and book an ARCtick-licensed tech for coil cleans ($120–$250).

Split system aircon cleaning kits on Amazon AU: https://www.amazon.com.au/s?k=split+system+air+conditioner+cleaning+kit&tag=mp1-home-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

General info only. Use an ARCtick-licensed tech for coils & repairs.

#AussieHomeUpkeep #AirconTipsAU #PowerBillSavings #HomeMaintenanceAU #Shorts
```
- **Exact Pinned Comment:**
```text
What temperature do you set your split system to in an Aussie summer? Drop your number and state below.

Split system aircon cleaning kits on Amazon AU: https://www.amazon.com.au/s?k=split+system+air+conditioner+cleaning+kit&tag=mp1-home-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
```

| Gate | Status | Notes |
|---|---|---|
| Technical | **PASS** | 1080×1920 H.264/AAC, 29.0s, -16.0 dB mean, no 0.0s silence, 92.2% Whisper |
| Originality & Policy | **PASS** | Cited energy.gov.au + AU 2026 cost guide, 6 distinct Pixabay film clips, ARCtick disclaimer |
| Disclosures | **PASS** | Plain-English Amazon AU disclosure (`mp1-home-22`) in description & pinned comment |
| Metadata | **PASS** | Title 55/60 chars, honest payoff, 5 relevant hashtags |
| Approval Lock | **PASS** | `visibility: private` — held locally pending Nathan's approval |

---

### Short #5 — The Silent Toilet Cistern Leak (AU 260L/Day Dye Test)
- **File Path:** `/workspace/MoneyPrinter/output/w1b2-aussie-home-upkeep/short-05-silent-toilet-leak-au.mp4`
- **SHA-256:** `055322029c5a46682f643c104fd8a3ff0ddeaf7f018973541c04aa4ddd23ab58`
- **ffprobe:** `1080×1920`, `h264` / `aac`, `30 fps`, `28.0s`, `14,917,824 bytes` (`4.26 Mbps`)
- **Audio QC:** `mean_volume = -16.1 dB`, `max_volume = -2.1 dB`, `dead_silence_at_0s = false`
- **Whisper QC (`faster-whisper base.en`, local CPU, $0):** **90.5% word accuracy** (**91.6% token recall**)
  - *Transcript:* *"A silent toilet system leak can waste up to 260 liters of water every single day without making a sound. That is nearly 95,000 liters a year going straight down the drain, according to SA Water. Test yours tonight in 10 minutes. Lift the system lid and drop a few drops of food coloring into the tank. Do not flush. If color shows up in the bowl, your outlet seal is leaking. Check your water meter after an hour with taps off, and call a licensed osy plumber for pipe work or tricky repairs. Because..."*
- **Visual Frame Check (3/3 inspected):** Frame 1 (`0.5s`) bathroom running water + `AU HOME CHECK: SILENT LEAK: 260L A DAY`; Mid (`14.0s`) chrome tap & water droplets + `TIP 2/4: 1. ADD FOOD COLOURING`; End (`27.2s`) soapy sink water + `TIP 4/4: 3. COLOUR = LEAKING SEAL`. Zero overlap, zero watermarks.
- **Cited AU Sources:** `https://www.sawater.com.au/residential/detecting-leaks`
- **Exact Title (55/60 chars):** `The Silent Toilet Leak Wasting 260L a Day (AU Dye Test)`
- **Exact Description:**
```text
According to SA Water, a running toilet cistern can waste up to 260 litres a day (~94,900 litres a year). Try the 10-minute food-colouring dye test tonight: add a few drops to the cistern without flushing—if colour reaches the bowl, the outlet seal is leaking. Confirm with a 1-hour water meter check and call a licensed Australian plumber for pipework or persistent leaks.

Toilet cistern seal & valve kits on Amazon AU: https://www.amazon.com.au/s?k=toilet+cistern+outlet+valve+seal+australia&tag=mp1-home-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

General info only. Use a licensed AU plumber for pipework & repairs.

#AussieHomeUpkeep #PlumbingTipsAU #WaterBillSavings #HomeMaintenanceAU #Shorts
```
- **Exact Pinned Comment:**
```text
Have you ever tried the food-colouring cistern test? Comment what you found (and your state) below.

Toilet cistern seal & valve kits on Amazon AU: https://www.amazon.com.au/s?k=toilet+cistern+outlet+valve+seal+australia&tag=mp1-home-22
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
```

| Gate | Status | Notes |
|---|---|---|
| Technical | **PASS** | 1080×1920 H.264/AAC, 28.0s, -16.1 dB mean, no 0.0s silence, 90.5% Whisper |
| Originality & Policy | **PASS** | Cited SA Water figures & 10-min dye test, 6 distinct Pixabay film clips, licensed AU plumber disclaimer |
| Disclosures | **PASS** | Plain-English Amazon AU disclosure (`mp1-home-22`) in description & pinned comment |
| Metadata | **PASS** | Title 55/60 chars, honest payoff, 5 relevant hashtags |
| Approval Lock | **PASS** | `visibility: private` — held locally pending Nathan's approval |

---

### Short #6 — Check the Back of Your Smoke Alarm Today (AU 10-Year Rule & QLD 2027)
- **File Path:** `/workspace/MoneyPrinter/output/w1b2-aussie-home-upkeep/short-06-smoke-alarm-expiry-au.mp4`
- **SHA-256:** `fd06389dd7bfe64f2434fef43b7c2c8d4312bc78296a8624b3bea9f1f49e50e2`
- **ffprobe:** `1080×1920`, `h264` / `aac`, `30 fps`, `29.4s`, `16,598,716 bytes` (`4.52 Mbps`)
- **Audio QC:** `mean_volume = -15.9 dB`, `max_volume = -2.1 dB`, `dead_silence_at_0s = false`
- **Whisper QC (`faster-whisper base.en`, local CPU, $0):** **93.1% word accuracy** (**93.1% token recall**)
  - *Transcript:* *"flip your smoke alarm over today, because if it is more than 10 years old, it is already passed its use by date. Fire and rescue NSW says every smoke alarm must be replaced every 10 years, tested monthly by holding the button for 5 seconds, and vacuumed every 6 months to clear dust. In Queensland, all homes need interconnected photoelectric alarms in every bedroom and hallway by 1 January, 2027. Never touch hardwired 240V wiring yourself. Always use a licensed Australian electrician. So..."*
- **Visual Frame Check (3/3 inspected):** Frame 1 (`0.5s`) immediate-motion fire flames + `AU HOME CHECK: CHECK YOUR SMOKE ALARM DATE`; Mid (`14.7s`) bright home curtain/bedroom + `TIP 2/4: MONTHLY: HOLD TEST 5 SEC`; End (`28.6s`) homeowner calling on phone + `TIP 4/4: QLD DEADLINE: 1 JAN 2027`. Zero overlap, zero watermarks.
- **Cited AU Sources:** `https://www.fire.nsw.gov.au/page.php?id=444`, `https://www.fire.qld.gov.au/prepare/fire/smoke-alarms/faq`
- **Exact Title (56/60 chars):** `Check the Back of Your Smoke Alarm Today (AU 10-Yr Rule)`
- **Exact Description:**
```text
Smoke alarms don't last forever. Fire and Rescue NSW advises replacing all smoke alarms every 10 years, testing monthly (hold the test button 5 seconds), and vacuuming dust every 6 months. In Queensland, all dwellings must have interconnected photoelectric alarms (AS 3786-2014) in every bedroom and hallway by 1 January 2027. Always use a licensed Australian electrician for hardwired 240V installations.

Safety info only. Use a licensed AU electrician for 240V alarms.

#AussieHomeUpkeep #SmokeAlarmsAU #HomeSafetyAU #QLDSmokeAlarms #Shorts
```
- **Exact Pinned Comment:**
```text
Check the expiry year on your hallway alarm—what year does yours say? Always use a licensed electrician for hardwired 240V replacements.
```

| Gate | Status | Notes |
|---|---|---|
| Technical | **PASS** | 1080×1920 H.264/AAC, 29.4s, -15.9 dB mean, no 0.0s silence, 93.1% Whisper |
| Originality & Policy | **PASS** | Cited FRNSW + QFD 1 Jan 2027 legislation, 6 distinct Pixabay film clips, licensed AU electrician disclaimer |
| Disclosures | **PASS** | Safety-only Short (no affiliate links on regulated 240V electrical work) |
| Metadata | **PASS** | Title 56/60 chars, honest payoff, 5 relevant hashtags |
| Approval Lock | **PASS** | `visibility: private` — held locally pending Nathan's approval |

---

## 3. Homelab Wishlist for `DrivenIdeaLab/MoneyPrinter-Lab` (Optional / Future Batches)

Batch 2 is 100% self-contained at $0.00 AUD on CPU, and for future batches MP1 would get the biggest quality/retention lift from these homelab capabilities:
1. **Bespoke Visuals & Diagrams (NanoBanana3 / Flux / Wan2.1):** Custom photorealistic AU home-maintenance B-roll (e.g., actual Australian split-system filter wash, cistern dye-test cutaway diagram, QLD interconnected photoelectric smoke alarm ceiling shot) to eliminate generic stock footage limits.
2. **GPU `faster-whisper large-v3-turbo`:** Sub-second, near-100% word-aligned transcription + forced alignment for kinetic captions and automated pronunciation QC.
3. **Local Neural AU Voices (Kokoro-82M / Chatterbox / F5-TTS):** Zero-rate-limit, expressive local Australian English voices with custom pacing/emphasis and zero cloud TTS dependency.
4. **NVENC Hardware Encoding (`h264_nvenc`):** Sub-5-second 1080×1920 60fps renders with subtle royalty-free BGM ducking.
