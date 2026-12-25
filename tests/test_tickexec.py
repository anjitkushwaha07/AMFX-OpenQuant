import unittest
from openquant.tickexec import Order,replay
class TickTests(unittest.TestCase):
    def test_spread(self):
        t=[('2025-01-01T00:00:00',100,101),('2025-01-01T00:00:01',110,111)]
        r=replay(t,Order(t[0][0],1,98,1));self.assertEqual(r['pnl'],9);self.assertEqual(r['reason'],'TP')
    def test_gap(self):
        t=[('2025-01-01T00:00:00',100,101),('2025-01-01T00:00:01',90,91)]
        self.assertEqual(replay(t,Order(t[0][0],1,98,1))['pnl'],-11)
    def test_invalid(self):
        with self.assertRaises(ValueError): replay([],Order('2025-01-01',1,98,1,1))
    def test_empty(self): self.assertIsNone(replay([],Order('2025-01-01',1,98,1)))
