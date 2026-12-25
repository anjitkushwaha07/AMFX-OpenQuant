"""Replay executable bid/ask quotes; no assumed intrabar ordering."""
from dataclasses import dataclass
from math import isfinite
from .advanced import stamp

@dataclass(frozen=True)
class Order:
    time: str
    side: int
    stop: float
    quantity: float
    rr: float = 2.0

def replay(ticks, order, commission=0., slippage=0., trailing=False, trail_distance_r=1.):
    """One order, filled at first quote at/after signal time; costs per unit."""
    if order.side not in (-1,1) or not all(isfinite(x) for x in (order.stop,order.quantity,order.rr,commission,slippage)) or min(order.stop,order.quantity)<=0 or order.rr<2 or min(commission,slippage)<0:
        raise ValueError('Invalid order')
    if not isfinite(trail_distance_r) or trail_distance_r<=0: raise ValueError("Invalid trailing distance")
    stop=order.stop; active=False
    d=order.side; start=stamp(order.time); last=None; entry=None
    for t,b,a in ticks:
        now=stamp(t)
        if not (isfinite(b) and isfinite(a) and 0<b<=a) or (last is not None and now<last): raise ValueError('Invalid quote')
        last=now
        if now<start: continue
        mark=(b if d==1 else a)-d*slippage
        if entry is None:
            entry=(a if d==1 else b)+d*slippage; entered=t
            risk=d*(entry-order.stop)+slippage+commission
            if d*(mark-order.stop)<=0 or risk<=0: return None
            target=entry+d*(order.rr*risk+commission)
        reason='trailing SL' if active and d*(mark-stop)<=0 else 'SL' if d*(mark-stop)<=0 else 'TP' if not trailing and d*(mark-target)>=0 else None
        if reason: break
        if trailing and (active or d*(mark-target)>=0):
            active=True
            candidate=mark-d*risk*trail_distance_r
            stop=max(stop,candidate) if d==1 else min(stop,candidate)
    else:
        if entry is None: return None
        reason='end'
    return dict(entry_time=entered,exit_time=t,entry=entry,exit=mark,reason=reason,pnl=order.quantity*(d*(mark-entry)-commission),r=(d*(mark-entry)-commission)/risk)
