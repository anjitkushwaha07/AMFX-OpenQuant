"""Chronological portfolio replay of precomputed trade outcomes, not a broker simulator."""
from .advanced import stamp
from math import isfinite

def simulate(trades, capital=10000, risk=.005, cap=.02):
    if not all(isfinite(x) for x in (capital,risk,cap)) or capital<=0 or not 0<risk<=cap<=1:
        raise ValueError('Invalid portfolio settings')
    events=[]
    for i,t in enumerate(trades):
        a,b=stamp(t['entry_time']),stamp(t['exit_time'])
        if b<=a or not isfinite(t['r']): raise ValueError('Invalid trade interval or R')
        events.extend([(a,1,i),(b,0,i)])
    equity=capital; active={}; result=[]; skipped=0
    for time,kind,i in sorted(events):
        if kind:
            amount=equity*risk
            if amount<=0 or sum(active.values())+amount>equity*cap+1e-9: skipped+=1; continue
            active[i]=amount
        elif i in active:
            pnl=active.pop(i)*trades[i]['r']; equity+=pnl
            result.append(dict(index=i,time=time.isoformat(),pnl=pnl,equity=equity))
    return dict(equity=equity,skipped=skipped,closed=result)
