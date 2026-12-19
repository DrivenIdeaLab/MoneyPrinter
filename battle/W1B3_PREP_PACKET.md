# Week 1 Batch 3 — Quality Bar v2 Prep Packet (MP1 / Aussie Home Upkeep)

- **Bot:** MP1 (`@AussieHomeUpkeep`, `https://www.youtube.com/@AussieHomeUpkeep`)
- **Batch:** W1B3 (Shorts #7–#10 — final 4 approve-first Shorts before auto-posting unlocks)
- **Render Status:** **HELD awaiting NanoBanana3 images in `MoneyPrinter-Lab/artifacts/mp1/`** (zero placeholder stock-only finals rendered; **ZERO public uploads**).
- **External Spend:** **$0.00 AUD**
- **MoneyPrinter-Lab PR (NanoBanana3 Job Queue):** https://github.com/DrivenIdeaLab/MoneyPrinter-Lab/pull/2 (branch `mp1/w1b3-nanobanana3-jobs`, commit `1bc3fcaeb86fe7593c966f63dfb1fbf49bdbfe6f`)

---

## 1. Queued NanoBanana3 Jobs (`DrivenIdeaLab/MoneyPrinter-Lab/jobs/mp1/`)

All 14 JSON job specs validated programmatically against `jobs/schema.json` (0 errors, `capability: "nanobanana3"`, `status: "queued"`):

| # | Job File | Dimensions | Purpose / Target Output |
|---|---|---|---|
| 1 | `jobs/mp1/mp1-brand-avatar.job.json` | 800×800 (1:1) | Channel avatar -> `artifacts/mp1/mp1-brand-avatar.png` |
| 2 | `jobs/mp1/mp1-brand-banner.job.json` | 2560×1440 (16:9, 1546×423 safe zone) | Channel banner -> `artifacts/mp1/mp1-brand-banner.png` |
| 3 | `jobs/mp1/mp1-short07-scene01-frame1.job.json` | 1080×1920 (9:16) | Short #7 Frame-1 visual proof (blocked gutter) -> `artifacts/mp1/mp1-short07-scene01-frame1.png` |
| 4 | `jobs/mp1/mp1-short07-scene02.job.json` | 1080×1920 (9:16) | Short #7 Scene 2 (corrugated leaf mesh) -> `artifacts/mp1/mp1-short07-scene02.png` |
| 5 | `jobs/mp1/mp1-short07-scene03.job.json` | 1080×1920 (9:16) | Short #7 Scene 3 (clear downpipe check) -> `artifacts/mp1/mp1-short07-scene03.png` |
| 6 | `jobs/mp1/mp1-short08-scene01-frame1.job.json` | 1080×1920 (9:16) | Short #8 Frame-1 visual proof (backed-up shower drain) -> `artifacts/mp1/mp1-short08-scene01-frame1.png` |
| 7 | `jobs/mp1/mp1-short08-scene02.job.json` | 1080×1920 (9:16) | Short #8 Scene 2 (heat-warped PVC trap) -> `artifacts/mp1/mp1-short08-scene02.png` |
| 8 | `jobs/mp1/mp1-short08-scene03.job.json` | 1080×1920 (9:16) | Short #8 Scene 3 (stainless hair catcher) -> `artifacts/mp1/mp1-short08-scene03.png` |
| 9 | `jobs/mp1/mp1-short09-scene01-frame1.job.json` | 1080×1920 (9:16) | Short #9 Frame-1 visual proof (daylight under front door) -> `artifacts/mp1/mp1-short09-scene01-frame1.png` |
| 10 | `jobs/mp1/mp1-short09-scene02.job.json` | 1080×1920 (9:16) | Short #9 Scene 2 (split AC near unsealed window) -> `artifacts/mp1/mp1-short09-scene02.png` |
| 11 | `jobs/mp1/mp1-short09-scene03.job.json` | 1080×1920 (9:16) | Short #9 Scene 3 (installing under-door seal strip) -> `artifacts/mp1/mp1-short09-scene03.png` |
| 12 | `jobs/mp1/mp1-short10-scene01-frame1.job.json` | 1080×1920 (9:16) | Short #10 Frame-1 visual proof (overloaded AU powerboard) -> `artifacts/mp1/mp1-short10-scene01-frame1.png` |
| 13 | `jobs/mp1/mp1-short10-scene02.job.json` | 1080×1920 (9:16) | Short #10 Scene 2 (safe board on side with overload switch) -> `artifacts/mp1/mp1-short10-scene02.png` |
| 14 | `jobs/mp1/mp1-short10-scene03.job.json` | 1080×1920 (9:16) | Short #10 Scene 3 (licensed AU sparky testing quad outlet) -> `artifacts/mp1/mp1-short10-scene03.png` |

---

## 2. Automated Quality Bar v2 Copy-Consistency & Live Amazon AU QC Summary

All 4 Batch 3 templates passed `validate_template_copy_consistency(..., require_direct_dp=True, verify_live_affiliate=True)` with **0 failures** and **0 topic overlap** against Shorts #1–#6:

| Short | Slug | Pillar | Title (Chars ≤60) | Amazon AU `dp/<ASIN>?tag=mp1-home-22` | Live HTTP | Copy-Consistency QC |
|---|---|---|---|---|---|---|
| #7 | `plumbing-blocked-gutters` | plumbing | `Blocked Gutters Before Storm Season? (AU Cost Check)` (52) | `https://www.amazon.com.au/dp/B0DHGJ4TGG?tag=mp1-home-22` | **200 OK** | **PASS** |
| #8 | `plumbing-chemical-drain-cleaners` | plumbing | `Stop Pouring Chemical Drain Cleaners Down Aussie Pipes` (54) | `https://www.amazon.com.au/dp/B09ZBN1XCG?tag=mp1-home-22` | **200 OK** | **PASS** |
| #9 | `aircon-draught-sealing` | aircon | `Stop Cooling the Street: 15-25% AU Draught Sealing Fix` (54) | `https://www.amazon.com.au/dp/B0BYJ1THH5?tag=mp1-home-22` | **200 OK** | **PASS** |
| #10 | `electrical-powerboard-overload` | electrical | `The Powerboard Mistake Behind 350+ NSW Fires a Year` (51) | *None (safety-only electrical Short)* | N/A | **PASS** |

---

## 3. Exact Batch 3 Scripts, Cited Sources & Verified Metadata (Shorts #7–#10)

### Short #7 — `plumbing-blocked-gutters` (Plumbing / Stormwater & Roof Gutters)
- **Title (52 chars):** `Blocked Gutters Before Storm Season? (AU Cost Check)`
- **Cited Source:** `https://hipages.com.au/discover/how-much-does-gutter-cleaning-cost` ($100–$600 whole-house gutter cleaning; $4–$7/m or $200–$250/hr)
- **Verified Live Amazon AU Product:** `https://www.amazon.com.au/dp/B0DHGJ4TGG?tag=mp1-home-22` (HTTP 200 — *4mm Corrugated - Gutter Guard Kit (Windspray)*)
- **Reason to Pick:** Sized for Australian corrugated roofs with 4mm mesh to keep gum leaves out of gutters while letting heavy storm runoff flow freely.
- **NanoBanana3 Scene Jobs:** `mp1-short07-scene01-frame1`, `mp1-short07-scene02`, `mp1-short07-scene03`
- **Script:**
  > One Aussie summer downpour into a blocked gutter can push water straight back into your roof cavity. According to hipages, a full Australian gutter clean typically runs 100 to 600 dollars, or about 4 to 7 dollars per metre. Clear gum leaves out of downpipes before storm season, or fit fine gutter guard mesh so rain flows freely. Never risk a slippery two-storey roof yourself—call a licensed Australian roof plumber for drainage repairs. Because
- **Description:**
  > One heavy Aussie summer storm can turn leaf-packed gutters into roof overflow and ceiling water damage. According to hipages, whole-house gutter cleaning in Australia typically costs $100-$600 (about $4-$7 per metre). Clear downpipes early or fit corrugated leaf mesh before wet season hits.
  >
  > 4mm Corrugated Gutter Guard Kit (Windspray) on Amazon AU: https://www.amazon.com.au/dp/B0DHGJ4TGG?tag=mp1-home-22
  > Why we picked it: Sized for Australian corrugated roofs with 4mm mesh to keep gum leaves out of gutters while letting heavy storm runoff flow freely.
  > As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
  >
  > General info only. Use a licensed AU plumber for roof drainage repairs.
  >
  > #AussieHomeUpkeep #GutterCleaningAU #StormPrepAU #HomeMaintenanceAU #Shorts
- **Pinned Comment:**
  > When did you last check your gutters and downpipes before storm season? Tell us your state and roof type below.
  >
  > 4mm Corrugated Gutter Guard Kit (Windspray) on Amazon AU: https://www.amazon.com.au/dp/B0DHGJ4TGG?tag=mp1-home-22
  > Why we picked it: Sized for Australian corrugated roofs with 4mm mesh to keep gum leaves out of gutters while letting heavy storm runoff flow freely.
  > As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

### Short #8 — `plumbing-chemical-drain-cleaners` (Plumbing / Drain Clogs)
- **Title (54 chars):** `Stop Pouring Chemical Drain Cleaners Down Aussie Pipes`
- **Cited Source:** `https://hipages.com.au/article/how_much_does_it_cost_to_clear_a_blocked_drain` ($200–$2,000 blocked drain clearing / pipe replacement)
- **Verified Live Amazon AU Product:** `https://www.amazon.com.au/dp/B09ZBN1XCG?tag=mp1-home-22` (HTTP 200 — *OXO Good Grips Stainless Steel Hair Catch Drain Protector*)
- **Reason to Pick:** Rust-resistant stainless steel mesh catches shower hair above the grate before clogs form, so you skip harsh drain chemicals.
- **NanoBanana3 Scene Jobs:** `mp1-short08-scene01-frame1`, `mp1-short08-scene02`, `mp1-short08-scene03`
- **Script:**
  > Pouring harsh chemical drain cleaner down a slow shower can turn a 200 dollar clog into a 2,000 dollar pipe repair. According to hipages, clearing a blocked drain in Australia starts around 200 dollars, but replacing damaged piping can hit 2,000 dollars. Caustic chemicals generate heat that warps PVC traps without clearing deep hair build-up. Drop a stainless steel hair catcher over the grate instead, and call a licensed Australian plumber if water keeps backing up. And that is why
- **Description:**
  > Caustic chemical drain cleaners generate intense heat that can warp PVC traps and corrode older pipes without clearing deep clogs. According to hipages, clearing a blocked drain in Australia starts around $200 and can reach $2,000 if damaged piping needs replacement. Catch hair at the grate first and call a licensed AU plumber for persistent blockages.
  >
  > OXO Good Grips Stainless Steel Hair Catch Drain Protector on Amazon AU: https://www.amazon.com.au/dp/B09ZBN1XCG?tag=mp1-home-22
  > Why we picked it: Rust-resistant stainless steel mesh catches shower hair above the grate before clogs form, so you skip harsh drain chemicals.
  > As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
  >
  > General info only. Use a licensed AU plumber for recurring drain clogs.
  >
  > #AussieHomeUpkeep #PlumbingTipsAU #BlockedDrain #HomeMaintenanceAU #Shorts
- **Pinned Comment:**
  > Have you switched to a stainless hair catcher or mechanical snake yet? Drop your best clog-prevention tip below.
  >
  > OXO Good Grips Stainless Steel Hair Catch Drain Protector on Amazon AU: https://www.amazon.com.au/dp/B09ZBN1XCG?tag=mp1-home-22
  > Why we picked it: Rust-resistant stainless steel mesh catches shower hair above the grate before clogs form, so you skip harsh drain chemicals.
  > As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

### Short #9 — `aircon-draught-sealing` (Aircon / Draught Sealing & Cooling Loss)
- **Title (54 chars):** `Stop Cooling the Street: 15-25% AU Draught Sealing Fix`
- **Cited Source:** `https://www.energy.gov.au/households/insulation-and-draught-proofing` (15%–25% heat loss reduction per CSIRO + keeping hot outdoor air out in summer)
- **Verified Live Amazon AU Product:** `https://www.amazon.com.au/dp/B0BYJ1THH5?tag=mp1-home-22` (HTTP 200 — *Door Draft Stopper Under Door Seal Strip Door Sweep for Interior/Exterior Doors*)
- **Reason to Pick:** Simple peel-and-stick under-door sweep seals wide bottom door gaps in minutes to keep cooled air inside and hot summer draughts out.
- **NanoBanana3 Scene Jobs:** `mp1-short09-scene01-frame1`, `mp1-short09-scene02`, `mp1-short09-scene03`
- **Script:**
  > If you can see daylight under your front door, you are literally paying to air-condition the street. Australia's energy dot gov dot au, citing CSIRO, says sealing household draughts can cut heat loss by 15 to 25 percent in winter and block hot outside air all summer. Check under external doors, around window frames, and along skirting boards. Fitting an under-door seal strip takes minutes and eases the load on your aircon—and use a licensed HVAC tech for any aircon faults. Remember,
- **Description:**
  > If you can see daylight under your front door, you are paying to air-condition the street. The Australian Government's energy.gov.au (citing CSIRO) notes that sealing household draughts around doors, windows, and skirting boards can cut heat loss by 15% to 25% and keep hot outside air out in summer so your aircon works far less.
  >
  > Under-Door Draft Stopper Seal Strip Sweep on Amazon AU: https://www.amazon.com.au/dp/B0BYJ1THH5?tag=mp1-home-22
  > Why we picked it: Simple peel-and-stick under-door sweep seals wide bottom door gaps in minutes to keep cooled air inside and hot summer draughts out.
  > As an Amazon Associate, we may earn from qualifying purchases at no extra cost.
  >
  > General info only. Use a licensed HVAC tech for aircon repairs.
  >
  > #AussieHomeUpkeep #EnergySavingAU #AirconTipsAU #DraughtSealing #Shorts
- **Pinned Comment:**
  > Try the daylight test under your front and back doors tonight—how big is the gap? Let us know below.
  >
  > Under-Door Draft Stopper Seal Strip Sweep on Amazon AU: https://www.amazon.com.au/dp/B0BYJ1THH5?tag=mp1-home-22
  > Why we picked it: Simple peel-and-stick under-door sweep seals wide bottom door gaps in minutes to keep cooled air inside and hot summer draughts out.
  > As an Amazon Associate, we may earn from qualifying purchases at no extra cost.

### Short #10 — `electrical-powerboard-overload` (Electrical — SAFETY-ONLY, ZERO AFFILIATE LINK)
- **Title (51 chars):** `The Powerboard Mistake Behind 350+ NSW Fires a Year`
- **Cited Sources:**
  - `https://www.fire.nsw.gov.au/fire-safety/home-fire-safety/topics/electrical-power-boards` (350+ NSW residential fires/yr from electrical faults; built-in overload switch; stand on side to prevent dust)
  - `https://hipages.com.au/discover/how-much-does-an-electrician-cost` ($80–$130 callout + $80–$100/hr licensed AU electrician)
- **Affiliate Link:** **NONE (strictly safety-only electrical Short — 0 affiliate links)**
- **NanoBanana3 Scene Jobs:** `mp1-short10-scene01-frame1`, `mp1-short10-scene02`, `mp1-short10-scene03`
- **Script:**
  > Plugging a double adapter into an already full powerboard is one of the fastest ways to overheat a home circuit. Fire and Rescue New South Wales reports over 350 residential house fires start from electrical faults in New South Wales every year. Use only power boards with a built-in overload switch, stand them on their side so dust stays out of unused sockets, and never daisy-chain boards. Need more outlets? An Australian sparky typically runs 80 to 130 dollars callout plus 80 to 100 an hour—never DIY wiring. So remember,
- **Description:**
  > Fire and Rescue NSW reports over 350 residential house fires in NSW each year are started by electrical faults, with overloaded power boards a major culprit. Never piggyback double adapters, only use boards with built-in overload safety switches, stand them on their side to stop dust collecting in unused sockets, and hire a licensed AU electrician (typically $80-$130 callout + $80-$100/hr via hipages) to add extra wall power points.
  >
  > Safety info only. DIY electrical work is illegal in AU—use a licensed electrician.
  >
  > #AussieHomeUpkeep #ElectricalSafetyAU #FireSafetyAU #HomeSafetyAU #Shorts
- **Pinned Comment:**
  > Check behind your TV and desk today—any piggybacked double adapters or dusty boards lying flat? Always use a licensed Australian electrician for extra wall power points.

---

## 4. Next Step (Unblocking Final Batch 3 Renders)
1. Merge `DrivenIdeaLab/MoneyPrinter-Lab` PR #2 and run the 14 queued `nanobanana3` jobs on Nathan's homelab so outputs land in `artifacts/mp1/`.
2. Pull `MoneyPrinter-Lab` artifacts locally, render Shorts #7–#10 with `frame1_visual_proof=True`, run full Publish-Guard + Whisper + Copy-Consistency QC, and submit exact-version SHA-256 hashes for Nathan's approve-first sign-off (posts 7–10 of 10).
