import unittest
from openquant.marked import simulate
class MarkedTests(unittest.TestCase):
    def test_floating(self):
        q=[('2025-01-01T00:00:00','X',100,101),('2025-01-01T00:01:00','X',99,100)]
        o=[dict(time=q[0][0],symbol='X',side=1,stop=95)]
        r=simulate(q,o); self.assertLess(r['equity'],r['balance']); self.assertEqual(len(r['open']),1)
    def test_stop(self):
        q=[('2025-01-01T00:00:00','X',100,101),('2025-01-01T00:01:00','X',94,95)]
        r=simulate(q,[dict(time=q[0][0],symbol='X',side=1,stop=95)]); self.assertEqual(len(r['closed']),1); self.assertLess(r['balance'],9950)
    def test_multiple(self):
        q=[('2025-01-01T00:00:00',s,100,101) for s in ['X','Y']]
        r=simulate(q,[dict(time=q[0][0],symbol=s,side=1,stop=95) for s in ['X','Y']]); self.assertEqual(len(r['open']),2)
