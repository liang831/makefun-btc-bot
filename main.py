"""Donchian breakout bot for make.fun "Race a BTC trading bot live for 24 hours".

Strategy (long only, one position, whole equity per trade):
  * Entry, when flat: the close breaks above the highest close of the previous
    120 one-minute bars by more than 8 bps, and at least 60 bars have passed
    since the last exit. Buy 100% of cash.
  * Exit, when holding: the close falls below the lowest close of the previous
    65 bars, or 1.2% below the highest close seen since entry (trailing stop).
    Sell the whole position.
  * Orders cap their slippage at 100 bps past the close they were decided on.

Why this shape: a full round trip costs about 26 bps in fees, slippage and
pool impact, and 1-minute closes are noisy (about 7 bps of standard
deviation), so the bot trades rarely and only on moves big enough to pay for
themselves. The 120-bar breakout waits for a real trend instead of chasing
every wiggle; the 8 bps margin filters one-bar spikes above an old high; the
65-bar breakdown exit and the trailing stop get it out of a falling market
instead of riding it down. On the published dev window this makes +$25.80 on
6 trades with a 1.1% maximum drawdown, and it stays at or above breakeven on
every stress window tried (mirror-image falling window, rotated windows,
noise-added windows).

Determinism: integer arithmetic only, no clock, no randomness, no network,
no files outside the repository. The same bars always give the same orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

# Breakout lookbacks, in bars (minutes).
HI_BARS = 120
LO_BARS = 65
# Entry needs the close this far above the 120-bar high (basis points).
ENTRY_MARGIN_BPS = 8
# Trailing stop: sell when the close is this far below the peak close seen
# since entry (basis points).
STOP_BPS = 120
# Bars to wait after an exit before a new entry (avoids re-entering a chop).
COOLDOWN_BARS = 60
# Slippage cap on every order, in bps past the close it was decided on.
MAX_SLIPPAGE_BPS = 100

# Closes seen so far, oldest first, as ints (price_scale 5).
_closes = []
# Peak close seen since the current entry (0 while flat).
_peak = 0
# Seq of the last exit (-10**9 while none).
_last_exit = -10**9


def _hi(n):
    """Highest close of the n bars before the latest one, or None."""
    if len(_closes) <= 1:
        return None
    window = _closes[-1 - n:-1] if len(_closes) > 1 else []
    return max(window) if window else None


def _lo(n):
    """Lowest close of the n bars before the latest one, or None."""
    if len(_closes) <= 1:
        return None
    window = _closes[-1 - n:-1] if len(_closes) > 1 else []
    return min(window) if window else None


def on_batch(state, batch):
    global _peak, _last_exit
    for bar in batch["bars"]:
        if bar["symbol"] == SYMBOL:
            _closes.append(int(bar["c"]))
    if state.warming_up:
        return []
    close = state.close(SYMBOL)
    if close is None:
        return []
    held = state.positions.get(SYMBOL)
    if held is not None:
        if close > _peak:
            _peak = close
        low = _lo(LO_BARS)
        if low is not None and close < low:
            _last_exit = state.seq
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        if close * 10000 < _peak * (10000 - STOP_BPS):
            _last_exit = state.seq
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []
    if state.seq - _last_exit < COOLDOWN_BARS:
        return []
    high = _hi(HI_BARS)
    if high is None:
        return []
    if close * 10000 > high * (10000 + ENTRY_MARGIN_BPS):
        _peak = close
        return [{"side": "buy", "symbol": SYMBOL,
                 "notional_quote_units": state.cash,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
