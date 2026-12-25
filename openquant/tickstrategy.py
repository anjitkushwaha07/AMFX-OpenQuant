"""Sequential closed-bar signals executed against chronological bid/ask quotes."""
from bisect import bisect_left, bisect_right
from math import isfinite
from .advanced import stamp, structure, aligned
from .engine import signals
from .tickexec import Order, replay


def backtest_ticks(bars, ticks, *, lookback=10, rr=2., risk=.005,
                   capital=10000., commission=0., slippage=0., daily_cap=.02,
                   models=None, extended=False, higher_minutes=0, trailing=False, trail_distance_r=1.):
    """Bars must be open-stamped; next bar open is earliest eligible fill.

    One position at a time. Daily budget is realized equity based, not a
    guarantee against gaps. Commission and slippage are per price unit.
    """
    if not all(isfinite(x) for x in (rr,risk,capital,commission,slippage,daily_cap)) or not (rr>=2 and 0<risk<=.05 and capital>0 and min(commission,slippage)>=0 and 0<daily_cap<=1):
        raise ValueError('Invalid risk settings')
    times=[stamp(t[0]) for t in ticks]
    if any(a>b for a,b in zip(times,times[1:])) or any(not (isfinite(b) and isfinite(a) and 0<b<=a) for _,b,a in ticks):
        raise ValueError('Invalid tick stream')
    bt=[stamp(b.time) for b in bars]
    if any(a>=b for a,b in zip(bt,bt[1:])): raise ValueError('Invalid bar ordering')
    candidates=list(signals(bars,lookback))
    if extended: candidates=sorted(candidates+list(structure(bars,lookback)),key=lambda x:x[0])
    if higher_minutes: candidates=aligned(bars,candidates,higher_minutes)
    equity=capital; day=None; start=capital; available=0; out=[]
    for i,d,kind,stop in candidates:
        if i+1>=len(bars) or equity<=0 or (models is not None and kind not in models): continue
        j=bisect_left(times,bt[i+1]);
        if j<available or j>=len(ticks): continue
        if i+2<len(bt) and times[j]>=bt[i+2]: continue
        date=times[j].date()
        if date!=day: day=date; start=equity
        budget=min(equity*risk,equity-start*(1-daily_cap))
        if budget<=0: continue
        t,b,a=ticks[j]; entry=(a if d==1 else b)+d*slippage
        unit=d*(entry-stop)+slippage+commission
        if unit<=0: continue
        result=replay(ticks[j:],Order(t,d,stop,budget/unit,rr),commission,slippage,trailing=trailing,trail_distance_r=trail_distance_r)
        if result is None: continue
        equity+=result['pnl']; available=bisect_right(times,stamp(result['exit_time']))
        out.append(dict(result,side=d,signal=kind,stop=stop,equity=equity))
    return out
