"""Indicator implementations. Outputs are aligned to the input length with
``None`` during the warm-up period."""
from __future__ import annotations

import math
from dataclasses import dataclass


def _check(prices, window):
    if window < 1:
        raise ValueError("window must be >= 1")
    if len(prices) == 0:
        raise ValueError("prices must be non-empty")


def sma(prices, window: int):
    """Simple moving average."""
    _check(prices, window)
    out = [None] * len(prices)
    if len(prices) < window:
        return out
    running = sum(prices[:window])
    out[window - 1] = running / window
    for i in range(window, len(prices)):
        running += prices[i] - prices[i - window]
        out[i] = running / window
    return out


def wma(prices, window: int):
    """Linearly weighted moving average (most recent price weighted highest)."""
    _check(prices, window)
    out = [None] * len(prices)
    denom = window * (window + 1) / 2
    for i in range(window - 1, len(prices)):
        s = sum(prices[i - window + 1 + k] * (k + 1) for k in range(window))
        out[i] = s / denom
    return out


def ema(prices, window: int):
    """Exponential moving average, seeded with the SMA of the first window."""
    _check(prices, window)
    out = [None] * len(prices)
    if len(prices) < window:
        return out
    k = 2.0 / (window + 1)
    prev = sum(prices[:window]) / window      # seed
    out[window - 1] = prev
    for i in range(window, len(prices)):
        prev = prices[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def rolling_std(prices, window: int, population: bool = True):
    """Rolling standard deviation (population by default)."""
    _check(prices, window)
    out = [None] * len(prices)
    for i in range(window - 1, len(prices)):
        chunk = prices[i - window + 1: i + 1]
        mean = sum(chunk) / window
        var = sum((x - mean) ** 2 for x in chunk) / (window if population else window - 1)
        out[i] = math.sqrt(var)
    return out


def rsi(prices, period: int = 14):
    """Relative Strength Index using Wilder's smoothing."""
    _check(prices, period)
    out = [None] * len(prices)
    if len(prices) <= period:
        return out

    gains = losses = 0.0
    for i in range(1, period + 1):
        change = prices[i] - prices[i - 1]
        gains += max(change, 0.0)
        losses += max(-change, 0.0)
    avg_gain = gains / period
    avg_loss = losses / period

    def _rsi(ag, al):
        if al == 0:
            return 100.0
        rs = ag / al
        return 100.0 - 100.0 / (1.0 + rs)

    out[period] = _rsi(avg_gain, avg_loss)
    for i in range(period + 1, len(prices)):
        change = prices[i] - prices[i - 1]
        gain = max(change, 0.0)
        loss = max(-change, 0.0)
        avg_gain = (avg_gain * (period - 1) + gain) / period
        avg_loss = (avg_loss * (period - 1) + loss) / period
        out[i] = _rsi(avg_gain, avg_loss)
    return out


@dataclass
class MACDResult:
    macd_line: list
    signal_line: list
    histogram: list


def macd(prices, fast: int = 12, slow: int = 26, signal: int = 9) -> MACDResult:
    """Moving Average Convergence Divergence (MACD line, signal line, histogram)."""
    if fast >= slow:
        raise ValueError("fast period must be < slow period")
    ema_fast = ema(prices, fast)
    ema_slow = ema(prices, slow)
    macd_line = [
        (f - s) if (f is not None and s is not None) else None
        for f, s in zip(ema_fast, ema_slow)
    ]
    # Signal line = EMA of the (non-None) MACD line, re-aligned to full length.
    valid = [(i, v) for i, v in enumerate(macd_line) if v is not None]
    signal_line = [None] * len(prices)
    if len(valid) >= signal:
        values = [v for _, v in valid]
        sig = ema(values, signal)
        for (orig_i, _), s in zip(valid, sig):
            signal_line[orig_i] = s
    histogram = [
        (m - s) if (m is not None and s is not None) else None
        for m, s in zip(macd_line, signal_line)
    ]
    return MACDResult(macd_line=macd_line, signal_line=signal_line, histogram=histogram)


@dataclass
class Bands:
    middle: list
    upper: list
    lower: list


def bollinger_bands(prices, window: int = 20, num_std: float = 2.0) -> Bands:
    """Bollinger Bands: SMA middle, +/- num_std rolling standard deviations."""
    mid = sma(prices, window)
    std = rolling_std(prices, window)
    upper = [(m + num_std * s) if m is not None else None for m, s in zip(mid, std)]
    lower = [(m - num_std * s) if m is not None else None for m, s in zip(mid, std)]
    return Bands(middle=mid, upper=upper, lower=lower)
