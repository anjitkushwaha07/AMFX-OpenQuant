import unittest
from openquant import Bar, signals, backtest, optimize

class RegressionTests(unittest.TestCase):
    def test_signals_do_not_look_ahead(self):
        bars = [Bar(str(i), 10+i, 11+i, 9+i, 10.5+i) for i in range(40)]
        self.assertEqual(list(signals(bars[:20], 3)), [s for s in signals(bars, 3) if s[0]<20])

    def test_nonfinite_cost_rejected(self):
        with self.assertRaises(ValueError):
            backtest([], cost=float('nan'))

    def test_empty_grid_rejected(self):
        with self.assertRaises(ValueError):
            optimize([], lookbacks=())

    def test_negative_higher_timeframe_rejected(self):
        with self.assertRaises(ValueError):
            backtest([], higher_minutes=-1)
