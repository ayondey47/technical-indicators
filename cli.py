"""Technical indicators CLI.

    python cli.py --demo
    python cli.py --csv prices.csv --column close --indicator rsi --period 14
    python cli.py --csv prices.csv --column close --indicator macd
    python cli.py --csv prices.csv --column close --indicator bollinger --window 20
"""
from __future__ import annotations

import argparse
import csv

from indicators import bollinger_bands, ema, macd, rsi, sma, wma


def _load(path, column):
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out.append(float(row[column]))
    return out


def _fmt(v):
    return "    .   " if v is None else f"{v:8.2f}"


def _print_series(name, series, prices, tail=12):
    print(f"=== {name} (last {tail}) ===")
    for i in range(max(0, len(prices) - tail), len(prices)):
        print(f"  {i:>4}  price {prices[i]:8.2f}   {name} {_fmt(series[i])}")
    print()


def _demo():
    prices = [44, 44.5, 43.8, 44.2, 45, 44.6, 45.3, 45.1, 44.9, 45.5,
              46, 45.8, 46.3, 47, 46.7, 47.2, 48, 47.5, 48.3, 49]
    _print_series("SMA5", sma(prices, 5), prices)
    _print_series("EMA5", ema(prices, 5), prices)
    _print_series("RSI14", rsi(prices, 14), prices)
    res = macd(prices, 5, 10, 4)
    print("=== MACD (line / signal / hist), last 6 ===")
    for i in range(len(prices) - 6, len(prices)):
        print(f"  {i:>4}  {_fmt(res.macd_line[i])} {_fmt(res.signal_line[i])} "
              f"{_fmt(res.histogram[i])}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Technical indicators")
    parser.add_argument("--csv")
    parser.add_argument("--column", default="close")
    parser.add_argument("--indicator", choices=["sma", "ema", "wma", "rsi", "macd", "bollinger"])
    parser.add_argument("--window", type=int, default=20)
    parser.add_argument("--period", type=int, default=14)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args(argv)

    if args.demo:
        _demo()
        return
    if args.csv and args.indicator:
        prices = _load(args.csv, args.column)
        if args.indicator == "sma":
            _print_series("SMA", sma(prices, args.window), prices)
        elif args.indicator == "ema":
            _print_series("EMA", ema(prices, args.window), prices)
        elif args.indicator == "wma":
            _print_series("WMA", wma(prices, args.window), prices)
        elif args.indicator == "rsi":
            _print_series("RSI", rsi(prices, args.period), prices)
        elif args.indicator == "macd":
            res = macd(prices)
            _print_series("MACD", res.macd_line, prices)
        elif args.indicator == "bollinger":
            bands = bollinger_bands(prices, args.window)
            _print_series("BB-upper", bands.upper, prices)
        return
    parser.print_help()


if __name__ == "__main__":
    main()
