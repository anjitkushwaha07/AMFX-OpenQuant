import unittest
from openquant.engine import Bar
from openquant.tickstrategy import backtest_ticks
class TickStrategy(unittest.TestCase):
    def setUp(self):
        self.bars=[Bar(f'2025-01-01T00:0{i}:00',100,101,99,100) for i in range(3)]+[Bar('2025-01-01T00:03:00',100,104,100,103),Bar('2025-01-01T00:04:00',103,120,102,118)]
        self.ticks=[('2025-01-01T00:04:00',103,103.1),('2025-01-01T00:04:01',120,120.1)]
    def test_execution(self):
        t=backtest_ticks(self.bars,self.ticks,lookback=3)
        self.assertEqual(len(t),1); self.assertEqual(t[0]['reason'],'TP'); self.assertGreaterEqual(t[0]['r'],2)
    def test_model_filter(self):
        self.assertEqual(backtest_ticks(self.bars,self.ticks,lookback=3,models={'FVG'}),[])
    def test_bad_ticks(self):
        with self.assertRaises(ValueError): backtest_ticks(self.bars,self.ticks[::-1],lookback=3)
    def test_invalid_risk(self):
        with self.assertRaises(ValueError): backtest_ticks(self.bars,self.ticks,risk=float('nan'))
