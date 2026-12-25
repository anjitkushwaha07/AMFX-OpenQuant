"""Declarative signal selection without executing user-supplied code."""
from dataclasses import dataclass
from math import isfinite
from .tickstrategy import backtest_ticks

@dataclass(frozen=True)
class Strategy:
    models: tuple[str, ...] = ('BOS','CHOCH','sweep','FVG')
    lookback: int = 10
    rr: float = 2.0
    higher_minutes: int = 0
    trailing: bool = True

    def __post_init__(self):
        if not isinstance(self.lookback,int) or not isinstance(self.higher_minutes,int) or not isfinite(self.rr) or not self.models or not set(self.models)<= {'BOS','CHOCH','sweep','FVG','OB','IDM'} or self.lookback<3 or not 2<=self.rr<100 or self.higher_minutes<0:
            raise ValueError('Invalid strategy configuration')

    def run(self,bars,ticks,**risk_settings):
        return backtest_ticks(bars,ticks,models=self.models,lookback=self.lookback,rr=self.rr,higher_minutes=self.higher_minutes,trailing=self.trailing,extended=True,**risk_settings)
