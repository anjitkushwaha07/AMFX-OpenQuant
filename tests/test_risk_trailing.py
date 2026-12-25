import unittest
from openquant.risk import entry_budget
from openquant.tickexec import Order,replay
class RiskTrailing(unittest.TestCase):
    def test_floating_lock(self):
        self.assertEqual(entry_budget(10000,-200,10000,0),0)
    def test_reserved(self):
        self.assertEqual(entry_budget(10000,0,10000,150),0)
    def test_normal(self):
        self.assertEqual(entry_budget(10000,0,10000,0),50)
    def test_trailing_buy(self):
        t=[('2025-01-01T00:00:00',100,101),('2025-01-01T00:00:01',110,111),('2025-01-01T00:00:02',115,116),('2025-01-01T00:00:03',111,112)]
        r=replay(t,Order(t[0][0],1,98,1),trailing=True)
        self.assertEqual(r['reason'],'trailing SL');self.assertEqual(r['pnl'],10)
    def test_trailing_sell(self):
        t=[('2025-01-01T00:00:00',100,101),('2025-01-01T00:00:01',89,90),('2025-01-01T00:00:02',84,85),('2025-01-01T00:00:03',88,89)]
        r=replay(t,Order(t[0][0],-1,103,1),trailing=True)
        self.assertEqual(r['reason'],'trailing SL');self.assertEqual(r['pnl'],11)
