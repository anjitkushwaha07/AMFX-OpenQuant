import unittest
from types import SimpleNamespace
from openquant.builder import Strategy
from openquant.monitor import snapshot
class NewTests(unittest.TestCase):
    def test_invalid_model(self):
        with self.assertRaises(ValueError): Strategy(models=('unknown',))
    def test_empty_replay(self):
        self.assertEqual(Strategy().run([],[]),[])
    def test_floating_lock(self):
        mt5=SimpleNamespace(account_info=lambda:SimpleNamespace(balance=10000,equity=9790))
        self.assertEqual(snapshot(mt5,10000,0)['entry_budget'],0)
    def test_missing_account(self):
        with self.assertRaises(RuntimeError): snapshot(SimpleNamespace(account_info=lambda:None),10000,0)
