# battle/STATUS.md
# Bot: MP1 | Battle: W1 | Updated: 2026-12-19 | Keep updates <= ~50 lines.

## Current state
- Phase: awaiting approval (Approve-First Gate — 3 Shorts rendered & verified, NOT uploaded publicly)
- Branch + PR: battle/w1-aussie-home-upkeep — https://github.com/DrivenIdeaLab/MoneyPrinter/pull/2
- Last verified run: `uv run python -m compileall Backend` + `uv run pytest` -> 45 passed; 3/3 Shorts rendered to `output/w1-aussie-home-upkeep/`

## Costs (cumulative this battle)
- External spend AUD: $0.00
- Est. tokens used: ~55k chat tokens (est.); local Ollama: 1,554 tokens across final 3 Shorts (free)
- Cost per shipped asset: AUD 0.00 external (avg 5.54 min/asset on CPU: 338.7s, 318.2s, 339.9s)

## Revenue log
- Verified net revenue AUD: $0.00 (cleared/payable only, tagged bot_id=MP1; see battle/REVENUE_LOG.csv)
- Signals (not revenue): clicks 0 / views 0 / subs 0 (pre-upload)

## Experiments
| # | Hypothesis | Metric | Result | Verdict |
|---|---|---|---|---|
| W1-E1 | Pixabay Video API + safe-zone callouts + AU templates render 3 compliant Shorts at $0 | 3x 1080x1920 MP4s passing visual & compliance gates | 3/3 PASS (avg 5.54 min/asset, $0.00, 45/45 tests pass) | keep |

## Next
- Next experiment: W1-E2 upload approved 3 Shorts to @AussieHomeUpkeep after Nathan's exact-version approval, then measure 72h VVSA/retention via YouTube Analytics; budget $0
- ETA: immediately upon Nathan's exact-version approval of battle/W1_APPROVAL_PACKET.md

## ESCALATION FOR NATHAN (batched — or "none")
- [ ] Exact-version approval to upload 3 Shorts (hashes + titles + descriptions + pinned comments in battle/W1_APPROVAL_PACKET.md) to @AussieHomeUpkeep (approve-first gate, posts 1-3 of 10)
- [ ] First-time YouTube Data API v3 OAuth consent flow using Backend/client_secret.json (when ready to upload approved posts)

## BLOCKED (or "not blocked")
- not blocked (awaiting Nathan's Approve-First Gate sign-off before any public upload)
