"""Mark-to-market entry budget. Does not guarantee a broker loss ceiling."""
from math import isfinite

def entry_budget(balance, floating_pnl, day_start_equity, reserved_risk, *, risk=.005, daily_cap=.02, portfolio_cap=.015):
    values=(balance,floating_pnl,day_start_equity,reserved_risk,risk,daily_cap,portfolio_cap)
    if not all(isfinite(v) for v in values) or day_start_equity<=0 or reserved_risk<0 or not 0<risk<=portfolio_cap<=1 or not 0<daily_cap<=1:
        raise ValueError('Invalid risk snapshot')
    equity=balance+floating_pnl
    return max(0.,min(equity*risk,equity*portfolio_cap-reserved_risk,equity-day_start_equity*(1-daily_cap)-reserved_risk))
