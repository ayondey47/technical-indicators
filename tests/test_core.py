import math

import pytest

from indicators import (
    Bands,
    bollinger_bands,
    ema,
    macd,
    rolling_std,
    rsi,
    sma,
    wma,
)


def test_sma_basic():
    out = sma([1, 2, 3, 4, 5], 3)
    assert out[:2] == [None, None]
    assert out[2] == pytest.approx(2.0)
    assert out[3] == pytest.approx(3.0)
    assert out[4] == pytest.approx(4.0)


def test_sma_short_series_all_none():
    assert sma([1, 2], 5) == [None, None]


def test_wma_weights_recent_more():
    # WMA of [1,2,3] window 3 = (1*1+2*2+3*3)/(1+2+3) = 14/6.
    out = wma([1, 2, 3], 3)
    assert out[2] == pytest.approx(14 / 6)


def test_ema_seed_is_sma():
    prices = [1, 2, 3, 4, 5, 6]
    out = ema(prices, 3)
    assert out[2] == pytest.approx((1 + 2 + 3) / 3)     # seed = SMA
    # Next EMA value follows the recurrence.
    k = 2 / (3 + 1)
    assert out[3] == pytest.approx(4 * k + out[2] * (1 - k))


def test_ema_constant_series_is_constant():
    out = ema([5] * 10, 4)
    assert all(v == pytest.approx(5) for v in out if v is not None)


def test_rolling_std_known():
    out = rolling_std([2, 4, 6], 3)        # mean 4, var = (4+0+4)/3
    assert out[2] == pytest.approx(math.sqrt(8 / 3))


def test_rsi_all_gains_is_100():
    out = rsi([1, 2, 3, 4, 5, 6, 7, 8], period=3)
    assert out[3] == pytest.approx(100.0)


def test_rsi_bounds_and_warmup():
    prices = [44, 44.5, 43.8, 44.2, 45, 44.6, 45.3, 45.1, 44.9, 45.5, 46, 45.8]
    out = rsi(prices, period=5)
    assert out[:5] == [None] * 5            # warm-up
    for v in out[5:]:
        assert 0.0 <= v <= 100.0


def test_rsi_falling_series_below_50():
    out = rsi([10, 9, 8, 7, 6, 5, 4], period=3)
    assert out[-1] < 50


def test_macd_histogram_identity():
    prices = [i + (i % 5) for i in range(60)]
    res = macd(prices, fast=5, slow=10, signal=4)
    for m, s, h in zip(res.macd_line, res.signal_line, res.histogram):
        if m is not None and s is not None:
            assert h == pytest.approx(m - s)


def test_macd_requires_fast_lt_slow():
    with pytest.raises(ValueError):
        macd([1, 2, 3, 4], fast=10, slow=5)


def test_bollinger_band_geometry():
    prices = [10, 11, 12, 11, 10, 9, 10, 11, 12, 13, 12, 11]
    bands = bollinger_bands(prices, window=5, num_std=2)
    assert isinstance(bands, Bands)
    # Where defined, middle is the SMA and the band is symmetric about it.
    mid = sma(prices, 5)
    for i in range(len(prices)):
        if bands.middle[i] is not None:
            assert bands.middle[i] == pytest.approx(mid[i])
            assert bands.upper[i] - bands.middle[i] == pytest.approx(
                bands.middle[i] - bands.lower[i])


def test_validation():
    with pytest.raises(ValueError):
        sma([1, 2, 3], 0)
    with pytest.raises(ValueError):
        sma([], 3)
