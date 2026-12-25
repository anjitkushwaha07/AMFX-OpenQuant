import unittest
from openquant import *
class Tests(unittest.TestCase):
    def setUp(self):self.b=[Bar(f'{i:03}',10+i,11+i,9+i,10.5+i) for i in range(40)]
    def test_signals(self):self.assertTrue(list(signals(self.b,3)))
    def test_rr(self):
        with self.assertRaises(ValueError):backtest(self.b,rr=1)
    def test_empty(self):self.assertEqual(metrics([])['trades'],0)
    def test_no_overlap(self):
        t=backtest(self.b,3);self.assertTrue(t);self.assertTrue(all(a['exit_time']<b['entry_time'] for a,b in zip(t,t[1:])))
    def test_next_bar(self):
        t=backtest(self.b,3);self.assertEqual(t[0]['entry_time'],'004')
    def test_monte(self):self.assertEqual(monte_carlo([{'r':2}],3),monte_carlo([{'r':2}],3))
    def test_cost(self):self.assertGreater(backtest(self.b,3,cost=.1)[0]['target'],backtest(self.b,3)[0]['target'])
    def test_opt(self):self.assertIn('holdout',optimize(self.b))
