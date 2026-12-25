"""Read-only MT5 bridge; uses the locally logged-in terminal, never stores credentials."""
import csv
from datetime import datetime, timezone

def download(symbol, timeframe, start, end, output):
    import MetaTrader5 as mt5
    allowed={'M1','M5','M15','H1','H4','D1'}
    if timeframe not in allowed or start>=end or start.tzinfo is None or end.tzinfo is None: raise ValueError('Invalid timeframe or UTC date range')
    if not mt5.initialize(): raise RuntimeError(str(mt5.last_error()))
    try:
        rates=mt5.copy_rates_range(symbol,getattr(mt5,'TIMEFRAME_'+timeframe),start,end)
        if rates is None or len(rates)==0: raise RuntimeError('No rates returned: '+str(mt5.last_error()))
        with open(output,'w',newline='',encoding='utf-8') as f:
            w=csv.writer(f);w.writerow(['time','open','high','low','close'])
            for r in rates: w.writerow([datetime.fromtimestamp(int(r['time']),timezone.utc).isoformat(),*[float(r[k]) for k in ('open','high','low','close')]])
        return len(rates)
    finally: mt5.shutdown()

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('symbol');p.add_argument('timeframe');p.add_argument('start');p.add_argument('end');p.add_argument('output');a=p.parse_args()
    print(download(a.symbol,a.timeframe,datetime.fromisoformat(a.start),datetime.fromisoformat(a.end),a.output))
