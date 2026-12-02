# BTC trading bot — make.fun bounty "Race a BTC trading bot live for 24 hours"
[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/liang831/makefun-btc-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/liang831/makefun-btc-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

Entry for https://make.fun/bounty/btc-race-24h-20261201-1800
($100 prize pool, 50 places paid; submit by **2026-12-03 02:00 CST**.)

## Strategy

Donchian breakout with a confirmation margin, a breakdown exit, a trailing
stop and a cooldown — long only, one position, whole equity per trade.

- **Entry, when flat:** the close breaks above the highest close of the
  previous 120 one-minute bars by more than **8 bps**, and at least **60 bars**
  have passed since the last exit. Buy 100% of cash.
- **Exit, when holding:** the close falls below the lowest close of the
  previous **65 bars**, or **1.2%** below the highest close seen since entry
  (trailing stop). Sell the whole position.
- Every order caps slippage at **100 bps** past the close it was decided on.

Why this shape: a full round trip costs about 26 bps (4 bps fee + 2 bps
modelled slippage + constant-product pool impact), and 1-minute closes are
noisy (about 7 bps of standard deviation), so the bot trades rarely and only
on moves big enough to pay for themselves. The 120-bar breakout waits for a
real trend instead of chasing every wiggle; the 8 bps margin filters one-bar
spikes above an old high; the 65-bar breakdown exit and the trailing stop get
it out of a falling market instead of riding it down.

## Result on the dev window (official kit grader)

- **Net PnL: +$25.80** (dev gate is > $0 — passed)
- Trades: **6** (3 buys, 3 sells — all three round trips profitable)
- Fees: $2.44 · Max drawdown: **1.1%**
- Determinism: two official grading runs produced byte-identical action
  logs (`action_log_sha256 d183ef04…`, `result_sha256 4d134bc2…`)

Stress tests with the same rules (independent scorer, validated to match the
official grader to the micro-USDC on two baselines): mirror-image falling
window +$1.27, rotated windows +$3.99 / +$28.57 / +$19.58, noise-added
windows +$22.84 / +$19.11 — never negative in any of the seven windows
tried. Edge cases through the real bot over the NDJSON protocol: flat market
0 orders, sideways chop 0 orders, a −30% crash after a +2.5% jump 1 buy + 1
sell for −$5.50 (−0.55%). See `TEST_LOG.md` for the full log.

For comparison on the same dev window: buy-and-hold +$25.26, momentum
+$29.67, rsi-bollinger −$14.90, adx-momentum −$40.00, ema-cross −$107.37,
hold-cash $0.00 (fails the gate).

## Files

- `main.py` — the bot (Python 3.13, standard library only).
- `vendor/makefun_bars.py` — the kit's Python SDK shim, copied byte-for-byte
  (sha256 `80452b00…`, matches the kit manifest; the rules explicitly allow a
  byte-identical copy under `vendor/`).
- `LICENSE` — MIT.

The kit's `skill.md` and `RULES.txt` are kept for reference in the sibling
folder `../makefun-btc-bot-dev/kit/` — they are deliberately NOT in this
repo, because extra non-authored files dilute the transcript authorship
gate (≥30% authored lines).

## How to run / grade locally

```sh
# from the bounty kit directory (makefun CLI):
node cli/makefun.mjs grade-local --kit . --bot /path/to/this/repo --driver process --json
```

Requires Python 3.13 on PATH (the grader runs `python3 -P -s /bot/main.py`).
The bot speaks `agent-fun/bars-replay/v1` NDJSON on stdin/stdout; it needs no
network, no clock and no files outside the repo, and is fully deterministic.

## Submission checklist (for the person submitting)

1. Create a **public** GitHub repo **after** the competition opened
   (2026-12-01 18:00 UTC) and push exactly these files.
2. Submit via the bounty page with the repo + the AI coding-agent session
   transcripts (the transcript gate needs ≥30% authored lines and ≥5
   assistant turns; the vendor shim is excluded from the count).
3. If the repo owner differs from the GitHub account linked at submission,
   add `.makefun/owner.json` stating the owner.
4. Prizes are paid in USDC on Solana; the winner binds their own Solana
   wallet at claim time (within 7 days of the results).
