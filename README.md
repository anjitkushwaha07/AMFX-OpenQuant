# AMFX OpenQuant

A Python research toolkit for testing closed-bar price-action ideas against OHLC and bid/ask data. The focus is reproducible experiments, not trading signals for sale or promises of returns.

## Getting started

Use Python 3.10 or newer. From the repository root:

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
python -m openquant example.csv --cost 0.1 --export trades.csv
```

The bundled CSV is synthetic. Replace it with your own broker data before drawing conclusions about gold. CSV columns are `time,open,high,low,close`; timestamps must be ISO formatted, increasing, and represent bar opens. Naive timestamps are treated as UTC.

## Research workflow

- `openquant.engine`: candle replay, metrics, bootstrap Monte Carlo and optimization.
- `openquant.advanced`: experimental order-block, inducement and higher-timeframe proxies.
- `openquant.tickstrategy`: sequential signal replay against bid/ask quotes; optional trailing.
- `openquant.builder.Strategy`: declarative selection of supported signal families.
- `openquant.research`: walk-forward evaluation, cost calculation and tick aggregation.
- `openquant.portfolio`: overlapping precomputed trade outcome replay, not a marked-to-market portfolio engine.
- `openquant.risk` and `monitor`: entry budget and read-only MT5 account snapshot.

Signals are simplified approximations of BOS, CHOCH, FVG, liquidity sweeps, OB and IDM. They are not a complete implementation of ICT. Entries follow closed bars; ambiguous candle fills favor the stop. Tick replay needs matching chronological quotes and bars. Costs are in price units per unit traded. Gaps can exceed risk budgets. Trailing exits can realize less than 2R. Higher timeframe aggregation assumes regular data without missing bars. Closed-trade drawdown is not floating drawdown.

## Optional integrations

Dashboard: `python -m pip install -e '.[dashboard]'`, then `streamlit run dashboard.py`.

API: `python -m pip install -e '.[api]'`. Set `OPENQUANT_API_KEY` in your environment and run `uvicorn openquant.api:app`. Send the key as `X-API-Key` to `/backtest`. Keep the service local; public deployments require TLS, rate limits and request-size limits.

MT5 history (Windows with an initialized terminal): `python -m pip install -e '.[mt5]'`, then `python -m openquant.mt5data XAUUSD M5 2025-01-01T00:00:00+00:00 2025-01-02T00:00:00+00:00 gold.csv`. Broker history availability varies. No orders are submitted.

## Release status

Version 0.12.0 is a research preview. Live order execution, full broker-grade portfolio simulation, real Gold validation, dashboard runtime validation and independent security review remain outstanding. Docker and Windows installation are provided but not validated here. No public release or community adoption is claimed. The project was developed with AI assistance. The owner must review the code and approve a license before open-source distribution.

See [execution assumptions](docs/model.md), [contributing](CONTRIBUTING.md), [changelog](CHANGELOG.md) and [release checklist](docs/release-checklist.md).

### Multi-position replay

`openquant.marked.simulate` accepts timestamped symbol quotes and scheduled orders, marks positions at bid/ask, and shares an equity-based entry budget. It uses fixed 2R targets and does not model margin, swaps, liquidity, or live broker execution. Open positions remain open at the end of the sample. Quotes across symbols must be chronological and synchronized; stale quotes can distort equity.
