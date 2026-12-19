# Week 1 Batch 3 — Approve-First Exact-Version Packet (MP1 / Aussie Home Upkeep)

- **Bot:** MP1 (`@AussieHomeUpkeep`, `https://www.youtube.com/@AussieHomeUpkeep`)
- **Batch:** W1B3 — Shorts #7–#10 (final 4 approve-first Shorts before auto-posting unlocks)
- **Quality Bar:** v2 (Frame-1 unobstructed photorealistic NanoBanana3 visual proof, direct verified-live Amazon AU `dp/<ASIN>?tag=mp1-home-22` links, automated copy-consistency QC, kinetic gold ASS captions, `en-AU-WilliamNeural`)
- **Upload Status:** **ZERO PUBLIC UPLOADS** — all 4 Shorts held `visibility: private` pending Nathan's exact-version hash approval.
- **External Spend:** **$0.00 AUD**
- **NanoBanana3 Homelab Source:** `DrivenIdeaLab/MoneyPrinter-Lab` `main` commit `0ba0506` (`/workspace/MoneyPrinter-Lab/artifacts/mp1/`, 0 stock fallback across all 4 Shorts)
- **Render Throughput:** **51.1s/asset average** (204.41s total wall clock across 4 Shorts; includes TTS + FFmpeg filtergraph + loudnorm + faster-whisper `base.en` QC)
- **Automated Tests:** `uv run python -m compileall Backend` + `IMAGEMAGICK_BINARY=/bin/true uv run pytest` -> **64 passed (100%)**

---

## 1. Exact-Version MP4 Summary & Automated QC Gate

| Short | File Path | SHA-256 | Video / Audio (`ffprobe`) | Duration | Loudness (Mean / Max / 0s Silence) | Whisper (`base.en`) | Copy-Consistency + Live Amazon AU QC | Visual 3-Frame QC | Gate |
|---|---|---|---|---|---|---|---|---|---|
| **#7** | `/workspace/MoneyPrinter/output/w1b3-aussie-home-upkeep/short-07-blocked-gutters-au.mp4` | `dc86c0e735497b01590b10c884df4d9e71215b9079ebe50722b64daab6508c27` | `1080x1920`, H.264/AAC, 30 fps, 8.43 MB (2.81 Mbps) | `23.97s` | `-15.9 dB` / `-2.2 dB` / `false` | **88.2%** acc / **96.1%** recall | **PASS** (HTTP 200 `B0DHGJ4TGG`) | **PASS** (0.5s unobstructed Frame 1, safe zones clean) | **GO (Approve-First)** |
| **#8** | `/workspace/MoneyPrinter/output/w1b3-aussie-home-upkeep/short-08-chemical-drain-cleaners-au.mp4` | `a233f7b0dd74ae99f74d35f1617e18fd90ff053ee357b6ed8c6cae7ff9acb20b` | `1080x1920`, H.264/AAC, 30 fps, 7.16 MB (2.25 Mbps) | `25.43s` | `-15.9 dB` / `-2.1 dB` / `false` | **84.3%** acc / **92.8%** recall | **PASS** (HTTP 200 `B09ZBN1XCG`) | **PASS** (0.5s unobstructed Frame 1, safe zones clean) | **GO (Approve-First)** |
| **#9** | `/workspace/MoneyPrinter/output/w1b3-aussie-home-upkeep/short-09-aircon-draught-sealing-au.mp4` | `c8c7ea0a4d8bd492daad861fe05bcfc55de3c6e1dbc35af94356226be76d6e6b` | `1080x1920`, H.264/AAC, 30 fps, 6.67 MB (2.00 Mbps) | `26.77s` | `-15.8 dB` / `-2.2 dB` / `false` | **95.3%** acc / **95.3%** recall | **PASS** (HTTP 200 `B0BYJ1THH5`) | **PASS** (0.5s unobstructed Frame 1, safe zones clean) | **GO (Approve-First)** |
| **#10** | `/workspace/MoneyPrinter/output/w1b3-aussie-home-upkeep/short-10-powerboard-overload-au.mp4` | `eeb5ef2db7614f1df2e0591ba5038a7ad36a6bf1e87cc5c963b41b4a3387fc02` | `1080x1920`, H.264/AAC, 30 fps, 6.94 MB (1.84 Mbps) | `30.13s` | `-15.5 dB` / `-2.2 dB` / `false` | **92.5%** acc / **98.9%** recall | **PASS** (0 affiliate links, safety-only) | **PASS** (0.5s unobstructed Frame 1, safe zones clean) | **GO (Approve-First)** |

- **Voice & Audio:** `edge-tts` `en-AU-WilliamNeural` (`rate="+8%"`, `pitch="+1Hz"`), single continuous pass, `-15 LUFS / -2.0 dBTP` loudnorm, leading silence trimmed (`dead_silence_at_0s=false`, zero clipping).
- **Visuals:** 3/3 NanoBanana3 PNGs per Short paced across 6 segments (`~4.0–5.0s/cut`) with alternating Ken Burns motion + `0.25s` `xfade` transitions, `frame1_visual_proof=True` (`0.0–1.0s` unobstructed), kinetic gold ASS captions + step-badged callout cards + progress bar + licensed-tradie disclaimer strictly inside YouTube Shorts safe zones (`y=384..1440`, `x=60..930`).
- **Visual Inspection Confirmation:** All 12 extracted frames (`0.5s`, `mid`, `near-end` across Shorts #7–#10) visually inspected — confirmed unobstructed Frame-1 visual proof at `0.5s`, crisp typography, safe-zone compliance, and zero watermarks.

---

## 2. Channel Branding Assets Ready (`@AussieHomeUpkeep`)

| Asset | Exact Path | Dimensions | Size | SHA-256 |
|---|---|---|---|---|
| **Channel Avatar** | `/workspace/MoneyPrinter-Lab/artifacts/mp1/mp1-brand-avatar.png` | `800x800` | 540,660 B | `9665e80254346c86ddd5322a3f35f10d4fb9fec31d4f903572c7dfaf3562282c` |
| **Channel Banner** | `/workspace/MoneyPrinter-Lab/artifacts/mp1/mp1-brand-banner.png` | `2560x1440` | 3,755,175 B | `a1b37ebf24427ac387c5dd609961e12db416f3c8062c8e21a88cfa2643367255` |

---

## 3. Exact Upload Metadata & Go/No-Go Compliance Gates (Shorts #7–#10)

### Short #7 — `plumbing-blocked-gutters` (Plumbing / Roof Gutters)
- **File:** `/workspace/MoneyPrinter/output/w1b3-aussie-home-upkeep/short-07-blocked-gutters-au.mp4`
- **SHA-256:** `dc86c0e735497b01590b10c884df4d9e71215b9079ebe50722b64daab6508c27`
- **Visibility:** `private` (Approve-First Gate)
- **Title (52/60 chars):** `Blocked Gutters Before Storm Season? (AU Cost Check)`
- **Verified Live Amazon AU Product:** `https://www.amazon.com.au/dp/B0DHGJ4TGG?tag=mp1-home-22` (HTTP 200 — *4mm Corrugated - Gutter Guard Kit (Windspray)*)
- **Hashtags:** `#AussieHomeUpkeep #GutterCleaningAU #StormPrepAU #HomeMaintenanceAU #Shorts`
- **Description:**
```text
One heavy Aussie summer storm can turn leaf-packed gutters into roof overflow and ceiling water damage. According to hipages, whole-house gutter cleaning in Australia typically costs $100-$600 (about $4-$7 per metre). Clear downpipes early or fit corrugated leaf mesh before wet season hits.

4mm Corrugated Gutter Guard Kit (Windspray) on Amazon AU: https://www.amazon.com.au/dp/B0DHGJ4TGG?tag=mp1-home-22
Why we picked it: Sized for Australian corrugated roofs with 4mm mesh to keep gum leaves out of gutters while letting heavy storm runoff flow freely.
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

General info only. Use a licensed AU plumber for roof drainage repairs.

#AussieHomeUpkeep #GutterCleaningAU #StormPrepAU #HomeMaintenanceAU #Shorts
```
- **Pinned Comment:**
```text
When did you last check your gutters and downpipes before storm season? Tell us your state and roof type below.

4mm Corrugated Gutter Guard Kit (Windspray) on Amazon AU: https://www.amazon.com.au/dp/B0DHGJ4TGG?tag=mp1-home-22
Why we picked it: Sized for Australian corrugated roofs with 4mm mesh to keep gum leaves out of gutters while letting heavy storm runoff flow freely.
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
```
- **Go/No-Go Gate:** Originality/NanoBanana3 scenes PASS | AU Cost Grounding (hipages) PASS | Safe Zones & Frame-1 Proof PASS | Amazon AU HTTP 200 + Disclosure PASS | Tradie Disclaimer PASS | Approve-First Private Lock PASS -> **GO**

---

### Short #8 — `plumbing-chemical-drain-cleaners` (Plumbing / Blocked Drains)
- **File:** `/workspace/MoneyPrinter/output/w1b3-aussie-home-upkeep/short-08-chemical-drain-cleaners-au.mp4`
- **SHA-256:** `a233f7b0dd74ae99f74d35f1617e18fd90ff053ee357b6ed8c6cae7ff9acb20b`
- **Visibility:** `private` (Approve-First Gate)
- **Title (54/60 chars):** `Stop Pouring Chemical Drain Cleaners Down Aussie Pipes`
- **Verified Live Amazon AU Product:** `https://www.amazon.com.au/dp/B09ZBN1XCG?tag=mp1-home-22` (HTTP 200 — *OXO Good Grips Stainless Steel Hair Catch Drain Protector*)
- **Hashtags:** `#AussieHomeUpkeep #PlumbingTipsAU #BlockedDrain #HomeMaintenanceAU #Shorts`
- **Description:**
```text
Caustic chemical drain cleaners generate intense heat that can warp PVC traps and corrode older pipes without clearing deep clogs. According to hipages, clearing a blocked drain in Australia starts around $200 and can reach $2,000 if damaged piping needs replacement. Catch hair at the grate first and call a licensed AU plumber for persistent blockages.

OXO Good Grips Stainless Steel Hair Catch Drain Protector on Amazon AU: https://www.amazon.com.au/dp/B09ZBN1XCG?tag=mp1-home-22
Why we picked it: Rust-resistant stainless steel mesh catches shower hair above the grate before clogs form, so you skip harsh drain chemicals.
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

General info only. Use a licensed AU plumber for recurring drain clogs.

#AussieHomeUpkeep #PlumbingTipsAU #BlockedDrain #HomeMaintenanceAU #Shorts
```
- **Pinned Comment:**
```text
Have you switched to a stainless hair catcher or mechanical snake yet? Drop your best clog-prevention tip below.

OXO Good Grips Stainless Steel Hair Catch Drain Protector on Amazon AU: https://www.amazon.com.au/dp/B09ZBN1XCG?tag=mp1-home-22
Why we picked it: Rust-resistant stainless steel mesh catches shower hair above the grate before clogs form, so you skip harsh drain chemicals.
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
```
- **Go/No-Go Gate:** Originality/NanoBanana3 scenes PASS | AU Cost Grounding (hipages) PASS | Safe Zones & Frame-1 Proof PASS | Amazon AU HTTP 200 + Disclosure PASS | Tradie Disclaimer PASS | Approve-First Private Lock PASS -> **GO**

---

### Short #9 — `aircon-draught-sealing` (Aircon / Energy Efficiency)
- **File:** `/workspace/MoneyPrinter/output/w1b3-aussie-home-upkeep/short-09-aircon-draught-sealing-au.mp4`
- **SHA-256:** `c8c7ea0a4d8bd492daad861fe05bcfc55de3c6e1dbc35af94356226be76d6e6b`
- **Visibility:** `private` (Approve-First Gate)
- **Title (54/60 chars):** `Stop Cooling the Street: 15-25% AU Draught Sealing Fix`
- **Verified Live Amazon AU Product:** `https://www.amazon.com.au/dp/B0BYJ1THH5?tag=mp1-home-22` (HTTP 200 — *Door Draft Stopper Under Door Seal Strip Door Sweep*)
- **Hashtags:** `#AussieHomeUpkeep #EnergySavingAU #AirconTipsAU #DraughtSealing #Shorts`
- **Description:**
```text
If you can see daylight under your front door, you are paying to air-condition the street. The Australian Government's energy.gov.au (citing CSIRO) notes that sealing household draughts around doors, windows, and skirting boards can cut heat loss by 15% to 25% and keep hot outside air out in summer so your aircon works far less.

Under-Door Draft Stopper Seal Strip Sweep on Amazon AU: https://www.amazon.com.au/dp/B0BYJ1THH5?tag=mp1-home-22
Why we picked it: Simple peel-and-stick under-door sweep seals wide bottom door gaps in minutes to keep cooled air inside and hot summer draughts out.
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

General info only. Use a licensed HVAC tech for aircon repairs.

#AussieHomeUpkeep #EnergySavingAU #AirconTipsAU #DraughtSealing #Shorts
```
- **Pinned Comment:**
```text
Try the daylight test under your front and back doors tonight—how big is the gap? Let us know below.

Under-Door Draft Stopper Seal Strip Sweep on Amazon AU: https://www.amazon.com.au/dp/B0BYJ1THH5?tag=mp1-home-22
Why we picked it: Simple peel-and-stick under-door sweep seals wide bottom door gaps in minutes to keep cooled air inside and hot summer draughts out.
As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
```
- **Go/No-Go Gate:** Originality/NanoBanana3 scenes PASS | AU Gov/CSIRO Grounding (energy.gov.au) PASS | Safe Zones & Frame-1 Proof PASS | Amazon AU HTTP 200 + Disclosure PASS | HVAC Disclaimer PASS | Approve-First Private Lock PASS -> **GO**

---

### Short #10 — `electrical-powerboard-overload` (Electrical Safety — Safety-Only, 0 Affiliate Links)
- **File:** `/workspace/MoneyPrinter/output/w1b3-aussie-home-upkeep/short-10-powerboard-overload-au.mp4`
- **SHA-256:** `eeb5ef2db7614f1df2e0591ba5038a7ad36a6bf1e87cc5c963b41b4a3387fc02`
- **Visibility:** `private` (Approve-First Gate)
- **Title (51/60 chars):** `The Powerboard Mistake Behind 350+ NSW Fires a Year`
- **Affiliate Link:** *None (safety-only electrical Short)*
- **Hashtags:** `#AussieHomeUpkeep #ElectricalSafetyAU #FireSafetyAU #HomeSafetyAU #Shorts`
- **Description:**
```text
Fire and Rescue NSW reports over 350 residential house fires in NSW each year are started by electrical faults, with overloaded power boards a major culprit. Never piggyback double adapters, only use boards with built-in overload safety switches, stand them on their side to stop dust collecting in unused sockets, and hire a licensed AU electrician (typically $80-$130 callout + $80-$100/hr via hipages) to add extra wall power points.

Safety info only. DIY electrical work is illegal in AU—use a licensed electrician.

#AussieHomeUpkeep #ElectricalSafetyAU #FireSafetyAU #HomeSafetyAU #Shorts
```
- **Pinned Comment:**
```text
Check behind your TV and desk today—any piggybacked double adapters or dusty boards lying flat? Always use a licensed Australian electrician for extra wall power points.
```
- **Go/No-Go Gate:** Originality/NanoBanana3 scenes PASS | FRNSW + hipages Grounding PASS | Safe Zones & Frame-1 Proof PASS | 0 Affiliate Links (Safety-Only) PASS | Illegal-DIY + Licensed Electrician Disclaimer PASS | Approve-First Private Lock PASS -> **GO**
