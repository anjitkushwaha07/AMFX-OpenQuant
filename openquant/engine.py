"""Deterministic, closed-bar research engine; no live execution."""
import csv, math, random, statistics
from dataclasses import dataclass
@dataclass(frozen=True)
class Bar:
    time: str
    open: float
    high: float
    low: float
    close: float

def load_csv(path):
    with open(path,newline='') as f:
        bars=[Bar(r['time'],*(float(r[k]) for k in ('open','high','low','close'))) for r in csv.DictReader(f)]
    from .advanced import stamp
    for i,b in enumerate(bars):
        stamp(b.time)
        if not all(math.isfinite(x) and x>0 for x in (b.open,b.high,b.low,b.close)) or b.low>min(b.open,b.close) or b.high<max(b.open,b.close) or (i and stamp(b.time)<=stamp(bars[i-1].time)):
            raise ValueError('Invalid OHLC or non-increasing ISO timestamps')
    return bars

def signals(bars, lookback=10):
    if lookback<3: raise ValueError('lookback >= 3')
    bias=0
    for i in range(lookback,len(bars)):
        b=bars[i]; prev=bars[i-lookback:i]; hi=max(x.high for x in prev); lo=min(x.low for x in prev)
        if b.close>hi: yield i,1,'CHOCH' if bias==-1 else 'BOS',lo; bias=1
        elif b.close<lo: yield i,-1,'CHOCH' if bias==1 else 'BOS',hi; bias=-1
        elif b.low<lo and b.close>lo: yield i,1,'sweep',b.low
        elif b.high>hi and b.close<hi: yield i,-1,'sweep',b.high
        elif b.low>bars[i-2].high: yield i,1,'FVG',bars[i-2].high
        elif b.high<bars[i-2].low: yield i,-1,'FVG',bars[i-2].low

def backtest(bars, lookback=10, rr=2, risk=.005, capital=10000, cost=0, daily_cap=0, trailing=False, extended=False, higher_minutes=0):
    if not all(math.isfinite(x) for x in (rr,risk,capital,cost,daily_cap)) or rr<2 or not 0<risk<=.05 or capital<=0 or cost<0 or higher_minutes<0: raise ValueError('Invalid risk settings')
    trades=[]; equity=capital; available=0; day=None; day_start=capital
    if not 0<=daily_cap<=1: raise ValueError("Invalid daily cap")
    candidates=list(signals(bars,lookback))
    if extended:
        from .advanced import structure
        candidates=sorted(candidates+list(structure(bars,lookback)),key=lambda x:x[0])
    if higher_minutes:
        from .advanced import aligned
        candidates=aligned(bars,candidates,higher_minutes)
    for i,d,kind,stop in candidates:
        if i+1<available or i+1>=len(bars) or equity<=0: continue
        from .advanced import stamp
        current_day=stamp(bars[i+1].time).date() if daily_cap else None
        if current_day!=day: day=current_day; day_start=equity
        if daily_cap and equity<=day_start*(1-daily_cap): continue
        entry=bars[i+1].open; dist=d*(entry-stop)
        if dist<=0: continue
        target=entry+d*(rr*(dist+cost)+cost); amount=min(equity*risk, max(0,equity-day_start*(1-daily_cap))) if daily_cap else equity*risk
        if amount<=0: continue
        qty=amount/(dist+cost); initial_stop=stop
        exit_price=bars[-1].close; j=len(bars)-1; reason='end'
        trail_active=False
        for j in range(i+1,len(bars)):
            b=bars[j]
            if d*(b.open-stop)<=0: exit_price=b.open; reason='SL gap'; break
            if not trailing and d*(b.open-target)>=0: exit_price=target; reason='TP'; break
            if (b.low<=stop if d==1 else b.high>=stop): exit_price=stop; reason='SL'; break
            if not trailing and (b.high>=target if d==1 else b.low<=target): exit_price=target; reason='TP'; break
            if trailing and (trail_active or d*(b.close-entry)>=rr*(dist+cost)+cost):
                trail_active=True
                candidate=b.close-d*dist
                stop=max(stop,candidate) if d==1 else min(stop,candidate)
        pnl=qty*(d*(exit_price-entry)-cost); equity+=pnl; available=j+1
        trades.append(dict(entry_time=bars[i+1].time,exit_time=bars[j].time,side=d,signal=kind,entry=entry,stop=initial_stop,target=None if trailing else target,exit=exit_price,reason=reason,pnl=pnl,r=pnl/amount,equity=equity))
    return trades

def metrics(trades, capital=10000):
    p=[t['pnl'] for t in trades]; peak=equity=capital; dd=0
    for x in p:
        equity+=x; peak=max(peak,equity); dd=max(dd,(peak-equity)/peak)
    loss=-sum(x for x in p if x<0)
    return dict(trades=len(p),win_rate=100*sum(x>0 for x in p)/len(p) if p else 0,net_profit=sum(p),max_closed_drawdown_pct=100*dd,profit_factor=sum(x for x in p if x>0)/loss if loss else None,wins=sum(x>0 for x in p),losses=sum(x<0 for x in p),breakeven=sum(x==0 for x in p),mean_r=statistics.mean(t['r'] for t in trades) if p else 0)

def monte_carlo(trades, runs=500, risk=.005, seed=42):
    if runs<1 or not 0<risk<=.05: raise ValueError('Invalid simulation settings')
    if not trades:return []
    rng=random.Random(seed); rs=[t['r'] for t in trades]; out=[]
    for _ in range(runs):
        e=1; peak=1; dd=0
        for r in rng.choices(rs,k=len(rs)):
            e=max(0,e*(1+r*risk)); peak=max(peak,e); dd=max(dd,1-e/peak)
        out.append({'return_pct':100*(e-1),'drawdown_pct':100*dd})
    return out

def optimize(bars, lookbacks=(5,10,20), ratios=(2,3), **kwargs):
    if not lookbacks or not ratios: raise ValueError('Empty parameter grid')
    if len(bars)<2: raise ValueError('At least two bars required')
    cut=int(len(bars)*.7); train=bars[:cut]; test=bars[cut:]; rows=[]
    for n in lookbacks:
        for rr in ratios:
            rows.append(dict(lookback=n,rr=rr,train=metrics(backtest(train,n,rr,**kwargs),kwargs.get('capital',10000))))
    rows.sort(key=lambda x:x['train']['net_profit'],reverse=True)
    best=rows[0]; return {'training':rows,'selected':best,'holdout':metrics(backtest(test,best['lookback'],best['rr'],**kwargs),kwargs.get('capital',10000))}
