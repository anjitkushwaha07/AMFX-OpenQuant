import unittest
from openquant.research import *
from openquant.report import html_report
class ResearchTests(unittest.TestCase):
    def test_cost(self): self.assertAlmostEqual(execution_cost(.2,.1,.1),.5)
    def test_invalid_cost(self):
        with self.assertRaises(ValueError): execution_cost(-1)
    def test_portfolio(self): self.assertEqual(portfolio_risk([dict(entry=10,stop=9,quantity=5)],100)['risk_pct'],5)
    def test_ticks(self):
        b=ticks_to_bars([('2025-01-01T00:00:00Z',1,3),('2025-01-01T00:00:30Z',3,5)])
        self.assertEqual((b[0].open,b[0].close),(2,4))
    def test_report(self): self.assertIn('Simulation only',html_report([]))
    def test_walk(self):
        from openquant.engine import load_csv
        self.assertTrue(walk_forward(load_csv('example.csv')))
