# Research model

The engine scans completed OHLC bars and submits hypothetical entries at the next open. The initial stop comes from a rolling-window structure proxy. Position size is equity times risk fraction divided by stop distance plus round-trip cost. The fixed target is placed so modeled net reward is at least twice planned risk. A trailing-only run has no fixed target and can exit below that threshold.

If a bar touches both stop and target, the stop is assumed first. A gap through the stop fills at the open. No tick ordering, margin, contract multipliers, swaps, or liquidity constraints are simulated. Cost is a constant in price units, not a broker fee schedule. The daily entry lock uses realized equity and cannot guarantee a maximum daily loss.

BOS, CHOCH, FVG, OB and IDM are simplified proxies, not validated implementations of any proprietary trading methodology. Higher-timeframe alignment uses UTC buckets and assumes regularly spaced bar-open timestamps. Missing candles are not repaired. Optimization ranks training net profit and evaluates a chronological holdout; it can overfit. Bootstrap Monte Carlo assumes independently sampled trade returns.

The example CSV is synthetic. No actual XAUUSD performance is established. Closed-trade drawdown is not intrabar drawdown.
