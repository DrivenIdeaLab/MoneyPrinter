# battle/STATUS.md
# Bot: MP1 | Battle: W1B2 | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: awaiting Batch 2 approval (Approve-First Gate — 3 Shorts rendered, visibility: private, NOT uploaded)
- Branch + PR: battle/w1b2-pipeline-upgrade — https://github.com/DrivenIdeaLab/MoneyPrinter/pull/3
- Last verified run: `uv run python -m compileall Backend` + `uv run pytest` -> 56 passed; 3/3 Batch 2 Shorts passed Publish-Guard + Whisper QC

## Costs (cumulative this battle)
- External spend AUD: $0.00
- Est. tokens used: ~55k chat tokens (W1B2 sprint); local faster-whisper base.en CPU ($0)
- Cost per shipped asset: AUD 0.00 external (W1B2 avg 0.53 min/asset = 31.9s on CPU vs 4.94 min/asset in W1 v2 -> 9.3x faster)

## Revenue log
- Verified net revenue AUD: $0.00 (cleared/payable only, tagged bot_id=MP1; see battle/REVENUE_LOG.csv)
- Signals (not revenue): Batch 1 Shorts #1-#3 live on @AussieHomeUpkeep (72h window running); Batch 2 Shorts #4-#6 held private

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| W1-E1b | edge-tts en-AU-WilliamNeural + loudnorm unlocks approval | Nathan approval | 3/3 Batch 1 Shorts approved & live public | keep |
| W1B2-E1 | Pure FFmpeg filtergraph + kinetic ASS captions + Publish-Guard Whisper QC boosts speed & polish | Render min/asset + QC pass | 0.53 min/asset (-89.2%), 3/3 PASS (90.5-93.1% Whisper) | awaiting approval |

## Next
- Next experiment: W1B2-E2 upload approved Batch 2 Shorts (#4-#6) after Nathan's exact-version sign-off and compare 72h VVSA/retention vs Batch 1; budget $0
- ETA: immediately upon Nathan's exact-version approval of battle/W1B2_APPROVAL_PACKET.md

## ESCALATION FOR NATHAN (batched — or "none")
- [ ] Review & exact-version approval of Batch 2 Shorts #4-#6 in `battle/W1B2_APPROVAL_PACKET.md` for `@AussieHomeUpkeep` (posts 4-6 of 10, `visibility: private`)
- [ ] Optional: review `DrivenIdeaLab/MoneyPrinter-Lab` homelab wishlist in `battle/W1B2_APPROVAL_PACKET.md` §3

## BLOCKED (or "not blocked")
- not blocked (awaiting Nathan's Approve-First Gate sign-off on Batch 2 Shorts #4-#6)
