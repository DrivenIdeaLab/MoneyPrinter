# battle/STATUS.md
# Bot: MP1 | Battle: W1 (v2) | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: awaiting v2 approval (Approve-First Gate — 3 Shorts re-rendered with neural AU voice, NOT uploaded)
- Branch + PR: battle/w1-aussie-home-upkeep — https://github.com/DrivenIdeaLab/MoneyPrinter/pull/2
- Last verified run: `uv run python -m compileall Backend` + `uv run pytest` -> 50 passed; 3/3 v2 Shorts rendered & frame-checked

## Costs (cumulative this battle)
- External spend AUD: $0.00
- Est. tokens used: ~85k chat tokens (est. cumulative W1); local Ollama: 1,606 tokens for v2 Shorts (3,680 cumulative W1, free)
- Cost per shipped asset: AUD 0.00 external (v2 avg 4.94 min/asset on CPU: 312.4s, 237.3s, 339.3s)

## Revenue log
- Verified net revenue AUD: $0.00 (cleared/payable only, tagged bot_id=MP1; see battle/REVENUE_LOG.csv)
- Signals (not revenue): clicks 0 / views 0 / subs 0 (pre-upload; Amazon AU tag mp1-home-22 live on Shorts #1-#2)

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| W1-E1 | Pixabay + safe zones + AU templates render 3 Shorts at $0 | Nathan review score | 3/10 (TikTok voice rated robotic) | pivot |
| W1-E1b | edge-tts en-AU-WilliamNeural + WordBoundary SRT + loudnorm + seamless loops raises quality | Nathan v2 approval | 3/3 PASS tech/visual/compliance (50/50 tests, $0) | awaiting approval |

## Next
- Next experiment: W1-E2 upload approved 3 v2 Shorts to @AussieHomeUpkeep after Nathan's exact-version approval, then review 72h VVSA/retention + mp1-home-22 clicks; budget $0
- ETA: immediately upon Nathan's exact-version approval of battle/W1_APPROVAL_PACKET.md

## ESCALATION FOR NATHAN (batched — or "none")
- [ ] Re-review & exact-version approval of 3 v2 Shorts (neural AU voice + mp1-home-22 links/disclosures in battle/W1_APPROVAL_PACKET.md) for @AussieHomeUpkeep (posts 1-3 of 10)
- [ ] First-time YouTube Data API v3 OAuth consent flow using Backend/client_secret.json (when ready to upload approved posts)

## BLOCKED (or "not blocked")
- not blocked (awaiting Nathan's Approve-First Gate sign-off on v2 before any public upload)
