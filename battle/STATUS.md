# battle/STATUS.md
# Bot: MP1 | Battle: W1B3 | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: W1B3 Quality Bar v2 prepped; awaiting NanoBanana3 homelab artifacts (0 placeholder renders, 0 public uploads)
- Branch + PR: battle/w1b3-quality-bar-v2 — https://github.com/DrivenIdeaLab/MoneyPrinter/pull/4 (Lab PR: https://github.com/DrivenIdeaLab/MoneyPrinter-Lab/pull/2)
- Last verified run: `compileall Backend` + `uv run pytest` -> 64 passed; 4/4 Batch 3 templates passed live Copy-Consistency + Amazon AU HTTP 200 QC

## Costs (cumulative this battle)
- External spend AUD: $0.00
- Est. tokens used: ~45k chat tokens (W1B3 prep + Lab job queue)
- Cost per shipped asset: AUD 0.00 external (final W1B3 renders held awaiting NanoBanana3 artifacts)

## Revenue log
- Verified net revenue AUD: $0.00 (cleared/payable only, tagged bot_id=MP1; see battle/REVENUE_LOG.csv)
- Signals (not revenue): Batch 1 Shorts #1-#3 live; Batch 2 Shorts #4-#6 scheduled (6/10 approve-first); Batch 3 Shorts #7-#10 prepped

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| W1B2-E1 | Pure FFmpeg + kinetic ASS + Whisper QC boosts speed & polish | Render min/asset + approval | 0.53 min/asset; PR #3 merged & scheduled | keep |
| W1B3-E1 | Quality Bar v2 (Frame-1 proof + direct dp/ASIN + copy QC + NanoBanana3) lifts CTR & clicks | Copy QC + 72h VVSA/clicks | 4/4 live QC PASS; 14 Lab jobs queued | awaiting homelab |

## Next
- Next experiment: W1B3-E2 render Shorts #7-#10 once NanoBanana3 PNGs land in `MoneyPrinter-Lab/artifacts/mp1/`, run Publish-Guard + Whisper QC, and submit exact-version hashes; budget $0
- ETA: immediately upon homelab artifacts arrival

## ESCALATION FOR NATHAN (batched — or "none")
- [ ] Merge `DrivenIdeaLab/MoneyPrinter-Lab` PR #2 and run the 14 queued `nanobanana3` jobs on homelab (2 branding + 12 Batch 3 scene PNGs -> `artifacts/mp1/`)
- [ ] Review & merge `DrivenIdeaLab/MoneyPrinter` PR #4 (Quality Bar v2 pipeline + verified Batch 3 scripts/ASINs)

## BLOCKED (or "not blocked")
- not blocked (final Batch 3 MP4 renders intentionally held per brief awaiting NanoBanana3 artifacts in `artifacts/mp1/`)
