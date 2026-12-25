"""Chronological validation, tick aggregation and portfolio risk utilities."""
from .engine import backtest, metrics, optimize, Bar
from .advanced import stamp
import math

def walk_forward(bars, train=300, test=100, **settings):
    if train<30 or test<1: raise ValueError('Invalid window sizes')
    results=[]
    for start in range(0,len(bars)-train-test+1,test):
        cut=start+train
        best=optimize(bars[start:cut],**settings)['selected']
        trades=backtest(bars[cut:cut+test],best['lookback'],best['rr'],**settings)
        results.append({'start':bars[cut].time,'end':bars[cut+test-1].time,'lookback':best['lookback'],'rr':best['rr'],'metrics':metrics(trades,settings.get('capital',10000))})
    return results

def ticks_to_bars(ticks, minutes=1):
    """Aggregate ordered (ISO time, bid, ask) ticks to midpoint OHLC, not tick execution."""
    from datetime import datetime, timezone
    if minutes<1: raise ValueError('Invalid interval')
    groups={}; last=None
    for t,b,a in ticks:
        ts=stamp(t).timestamp()
        if not (math.isfinite(b) and math.isfinite(a) and 0<b<=a) or (last is not None and ts<last): raise ValueError('Invalid tick')
        last=ts; k=int(ts)//(minutes*60)*(minutes*60); groups.setdefault(k,[]).append((b+a)/2)
    return [Bar(datetime.fromtimestamp(k,timezone.utc).isoformat(),v[0],max(v),min(v),v[-1]) for k,v in groups.items()]

def portfolio_risk(positions, equity):
    """Aggregate planned cash risk; no correlation or margin model."""
    if not math.isfinite(equity) or equity<=0: raise ValueError('Invalid equity')
    total=0
    for p in positions:
        r=abs(p['entry']-p['stop'])*p['quantity']+p.get('cost',0)
        if not math.isfinite(r) or p['quantity']<0 or p.get('cost',0)<0: raise ValueError('Invalid position')
        total+=r
    return {'cash_risk':total,'risk_pct':100*total/equity}

def execution_cost(spread=0, slippage=0, commission_per_unit=0):
    vals=(spread,slippage,commission_per_unit)
    if any(not math.isfinite(v) or v<0 for v in vals): raise ValueError('Invalid cost')
    return spread+2*slippage+commission_per_unit
