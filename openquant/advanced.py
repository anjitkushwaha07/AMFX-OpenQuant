"""Optional causal structure proxies and higher timeframe alignment."""
from datetime import datetime, timezone
from .engine import Bar

def stamp(s):
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    return d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d.astimezone(timezone.utc)

def aggregate(bars, minutes):
    if minutes<=0: raise ValueError('minutes must be positive')
    groups={}
    for b in bars:
        k=int(stamp(b.time).timestamp())//(minutes*60)*(minutes*60)
        groups.setdefault(k,[]).append(b)
    return [Bar(datetime.fromtimestamp(k+minutes*60,timezone.utc).isoformat(),v[0].open,max(x.high for x in v),min(x.low for x in v),v[-1].close) for k,v in sorted(groups.items())]

def structure(bars, n=10):
    """OB: last opposing candle before break; IDM proxy: internal sweep in bias."""
    bias=0
    for i in range(n,len(bars)):
        b=bars[i]; prev=bars[i-n:i]; hi=max(x.high for x in prev); lo=min(x.low for x in prev)
        d=1 if b.close>hi else -1 if b.close<lo else 0
        if d:
            bias=d
            ob=next((x for x in reversed(prev) if d*(x.close-x.open)<0),None)
            if ob: yield i,d,'OB',ob.low if d==1 else ob.high
        elif bias and i>=3:
            p=bars[i-3:i]; level=min(x.low for x in p) if bias==1 else max(x.high for x in p)
            if (b.low<level<b.close if bias==1 else b.high>level>b.close): yield i,bias,'IDM',b.low if bias==1 else b.high

def aligned(bars, candidates, minutes):
    h=aggregate(bars,minutes); j=0; bias=0
    for i,d,kind,stop in candidates:
        now=stamp(bars[i].time)
        while j<len(h) and stamp(h[j].time)<=now:
            if j: bias=1 if h[j].close>h[j-1].high else -1 if h[j].close<h[j-1].low else bias
            j+=1
        if bias==d: yield i,d,kind,stop
