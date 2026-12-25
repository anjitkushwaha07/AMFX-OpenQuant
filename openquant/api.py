"""Local research API. Do not expose publicly without authentication and limits."""
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field
from .engine import Bar, backtest, metrics
from .advanced import stamp
import math, os, secrets
app=FastAPI(title='AMFX OpenQuant',version='0.12.0')
class Candle(BaseModel):
    time:str
    open:float
    high:float
    low:float
    close:float
class Request(BaseModel):
    bars:list[Candle]=Field(min_length=1,max_length=10000)
    risk:float=Field(default=.005,gt=0,le=.05)
    cost:float=Field(default=0,ge=0)
@app.get('/health')
def health(): return {'status':'ok'}
@app.post('/backtest')
def run(req:Request, x_api_key: str | None = Header(default=None)):
    key=os.environ.get("OPENQUANT_API_KEY")
    if not key: raise HTTPException(503,"Configure OPENQUANT_API_KEY")
    if not x_api_key or not secrets.compare_digest(x_api_key.encode(),key.encode()): raise HTTPException(401,"Invalid API key")
    try:
        bars=[Bar(**b.model_dump()) for b in req.bars]
        for i,b in enumerate(bars):
            stamp(b.time)
            if not all(math.isfinite(x) and x>0 for x in (b.open,b.high,b.low,b.close)) or b.low>min(b.open,b.close) or b.high<max(b.open,b.close) or (i and stamp(b.time)<=stamp(bars[i-1].time)): raise ValueError('Invalid bars')
        t=backtest(bars,risk=req.risk,cost=req.cost);return {'metrics':metrics(t),'trades':t}
    except ValueError as e: raise HTTPException(422,str(e)) from e
