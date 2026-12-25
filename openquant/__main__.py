"""Command-line entry point for reproducible research runs."""
import argparse
import csv
import json
from pathlib import Path
from .engine import backtest, load_csv, metrics, optimize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--cost', type=float, default=0)
    parser.add_argument('--risk', type=float, default=.005)
    parser.add_argument('--capital', type=float, default=10000)
    parser.add_argument('--rr', type=float, default=2)
    parser.add_argument('--lookback', type=int, default=10)
    parser.add_argument('--daily-cap', type=float, default=.02)
    parser.add_argument('--higher-minutes', type=int, default=0)
    parser.add_argument('--extended', action='store_true')
    parser.add_argument('--trailing', action='store_true')
    parser.add_argument('--optimize', action='store_true')
    parser.add_argument('--export', type=Path)
    args = parser.parse_args()
    settings = dict(cost=args.cost, risk=args.risk, capital=args.capital,
                    daily_cap=args.daily_cap, higher_minutes=args.higher_minutes,
                    extended=args.extended, trailing=args.trailing)
    try:
        bars = load_csv(args.csv)
        if args.optimize:
            if args.export:
                parser.error('--export is for single backtests only')
            result = optimize(bars, **settings)
        else:
            trades = backtest(bars, args.lookback, args.rr, **settings)
            result = metrics(trades, args.capital)
            if args.export:
                fields = ['entry_time','exit_time','side','signal','entry','stop','target','exit','reason','pnl','r','equity']
                with args.export.open('w', newline='', encoding='utf-8') as stream:
                    writer = csv.DictWriter(stream, fieldnames=fields)
                    writer.writeheader()
                    writer.writerows(trades)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, KeyError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
