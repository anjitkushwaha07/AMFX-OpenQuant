"""Multi-position quote replay with shared equity and reserved stop risk."""
from math import isfinite
from .advanced import stamp
from .risk import entry_budget

def simulate(quotes, orders, capital=10000., risk=.005, daily_cap=.02, portfolio_cap=.015, commission=0.):
    """Quotes: (time, symbol, bid, ask). Orders: time, symbol, side, stop.
    Orders fill on the next available quote for their symbol. No live orders.
    Commission is round-trip per unit. Open positions are marked at executable quotes.
    """
    if not isfinite(capital) or capital<=0 or not isfinite(commission) or commission<0: raise ValueError('Invalid capital or cost')
    entry_budget(capital,0,capital,0,risk=risk,daily_cap=daily_cap,portfolio_cap=portfolio_cap)
    pending=sorted([(stamp(o['time']),i,o) for i,o in enumerate(orders)])
    for _,_,o in pending:
        if o['side'] not in (-1,1) or not isfinite(o['stop']) or o['stop']<=0: raise ValueError('Invalid order')
    balance=capital; active=[]; marks={}; closed=[]; curve=[]; skipped=0; day=None; start=capital; last=None
    def pnl(p): return p['qty']*(p['side']*(marks[p['symbol']][0 if p['side']==1 else 1]-p['entry'])-commission)
    for t,s,b,a in quotes:
        now=stamp(t)
        if (last is not None and now<last) or not (isfinite(b) and isfinite(a) and 0<b<=a): raise ValueError('Invalid quote')
        last=now
        if now.date()!=day:
            start=balance+sum(pnl(p) for p in active); day=now.date()
        marks[s]=(b,a)
        for p in active[:]:
            if p['symbol']!=s: continue
            mark=b if p['side']==1 else a
            if p['side']*(mark-p['stop'])<=0 or p['side']*(mark-p['target'])>=0:
                profit=pnl(p); balance+=profit; active.remove(p); closed.append(dict(p,exit_time=t,pnl=profit))
        for item in pending[:]:
            when,i,o=item
            if when>now or o['symbol']!=s: continue
            pending.remove(item); d=o['side']; entry=a if d==1 else b; mark=b if d==1 else a
            unit=d*(entry-o['stop'])+commission
            floating=sum(pnl(p) for p in active)
            reserved=sum(p['qty']*max(0,p['side']*(marks[p['symbol']][0 if p['side']==1 else 1]-p['stop'])) for p in active)
            budget=entry_budget(balance,floating,start,reserved,risk=risk,daily_cap=daily_cap,portfolio_cap=portfolio_cap)
            if unit<=0 or d*(mark-o['stop'])<=0 or budget<=0: skipped+=1; continue
            active.append(dict(index=i,symbol=s,side=d,entry=entry,stop=o['stop'],target=entry+d*(2*unit+commission),qty=budget/unit,entry_time=t))
        floating=sum(pnl(p) for p in active); curve.append(dict(time=t,balance=balance,equity=balance+floating))
    return dict(balance=balance,equity=curve[-1]['equity'] if curve else capital,closed=closed,open=active,curve=curve,skipped=skipped,unfilled=len(pending))
