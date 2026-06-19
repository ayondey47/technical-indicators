"""Technical indicators for price series -- SMA, EMA, WMA, RSI, MACD, and
Bollinger Bands -- implemented from scratch in pure Python (no pandas/NumPy).

Every function takes a list of prices and returns a list aligned to the input,
with ``None`` in the warm-up positions where the indicator isn't defined yet.
"""

from .core import (
    sma,
    ema,
    wma,
    rsi,
    macd,
    bollinger_bands,
    rolling_std,
    MACDResult,
    Bands,
)

__all__ = [
    "sma", "ema", "wma", "rsi", "macd", "bollinger_bands", "rolling_std",
    "MACDResult", "Bands",
]
