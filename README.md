# Technical Indicators

[![tests](https://github.com/ayondey47/technical-indicators/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/technical-indicators/actions/workflows/tests.yml)

A clean, from-scratch library of the indicators every charting/backtesting stack
needs — **SMA, EMA, WMA, RSI, MACD, Bollinger Bands** — in **pure Python**, no
pandas or NumPy.

Every function takes a list of prices and returns a list **aligned to the input
length**, with `None` in the warm-up positions where the indicator isn't defined
yet — so outputs line up index-for-index with your price series.

## Use it

```bash
python cli.py --demo
python cli.py --csv prices.csv --column close --indicator rsi --period 14
python cli.py --csv prices.csv --column close --indicator macd
python cli.py --csv prices.csv --column close --indicator bollinger --window 20
```

```python
from indicators import sma, ema, wma, rsi, macd, bollinger_bands

sma(prices, window=20)
ema(prices, window=12)            # seeded with the SMA of the first window
rsi(prices, period=14)            # Wilder's smoothing, bounded 0-100

res = macd(prices, fast=12, slow=26, signal=9)
res.macd_line, res.signal_line, res.histogram

bands = bollinger_bands(prices, window=20, num_std=2)
bands.middle, bands.upper, bands.lower
```

## Implementation notes

- **EMA** is seeded with the SMA of the first `window` prices, then follows the
  `k = 2/(n+1)` recurrence.
- **RSI** uses Wilder's smoothing; an all-gains series returns 100, a falling
  series drops below 50.
- **MACD** signal line is the EMA of the MACD line, re-aligned to the full series;
  histogram = MACD − signal (verified by test).
- **Bollinger Bands** are the SMA ± `num_std` rolling (population) standard
  deviations, symmetric about the middle band.

## Tests

```bash
pytest -q
```

Pin SMA/WMA/EMA/rolling-std to hand-computed values, the EMA seed equals the SMA,
RSI bounds and direction, the MACD histogram identity, and Bollinger band
geometry. Python 3.10 / 3.11 / 3.12. Stdlib only.

---

*Part of an investing/trading-tools portfolio by
[Ayon Dey](https://github.com/ayondey47). MIT licensed.*
