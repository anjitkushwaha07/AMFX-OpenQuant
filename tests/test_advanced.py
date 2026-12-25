import unittest
from openquant import *
from openquant.advanced import aggregate,structure
class Advanced(unittest.TestCase):
    def test_aggregate(self):
        b=[Bar('2024-01-01T00:00:00',10,12,9,11),Bar('2024-01-01T00:01:00',11,13,10,12)]
        h=aggregate(b,5)[0];self.assertEqual((h.open,h.high,h.low,h.close),(10,13,9,12));self.assertIn('00:05',h.time)
    def test_net_rr(self):
        b=[Bar(str(i),10+i,11+i,9+i,10.5+i) for i in range(80)]
        t=backtest(b,3,cost=.1);self.assertTrue(t);self.assertAlmostEqual(t[0]['r'],2)
    def test_trailing(self):
        b=[Bar(str(i),10+i,11+i,9+i,10.5+i) for i in range(80)]
        self.assertIsNone(backtest(b,3,trailing=True)[0]['target'])
    def test_cap_validation(self):
        with self.assertRaises(ValueError):backtest([],daily_cap=2)
