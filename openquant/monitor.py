"""Read-only terminal risk monitor; no orders are transmitted."""
from .risk import entry_budget

def snapshot(mt5, day_start_equity, reserved_risk, **settings):
    account=mt5.account_info()
    if account is None:
        raise RuntimeError('Account information unavailable')
    balance=float(account.balance)
    equity=float(account.equity)
    return {'balance':balance,'equity':equity,'floating_pnl':equity-balance,
            'entry_budget':entry_budget(balance,equity-balance,day_start_equity,reserved_risk,**settings)}
