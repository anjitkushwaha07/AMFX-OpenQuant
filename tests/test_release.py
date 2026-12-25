import unittest, os
from unittest.mock import patch
from openquant.portfolio import simulate
class Portfolio(unittest.TestCase):
    def test_overlap(self):
        t=dict(entry_time='2025-01-01T00:00:00',exit_time='2025-01-01T01:00:00',r=2)
        r=simulate([t,t],risk=.01,cap=.01)
        self.assertEqual(r['skipped'],1); self.assertEqual(r['equity'],10200)
    def test_api(self):
        try:
            from fastapi.testclient import TestClient
            from openquant.api import app
        except ImportError: self.skipTest('API extras unavailable')
        c=TestClient(app)
        payload={'bars':[dict(time='2025-01-01',open=1,high=1,low=1,close=1)]}
        with patch.dict(os.environ,{'OPENQUANT_API_KEY':'test-key'}):
            self.assertEqual(c.post('/backtest',json=payload).status_code,401)
            self.assertEqual(c.post('/backtest',json=payload,headers={'x-api-key':'test-key'}).status_code,200)
            payload['bars'][0]['time']='invalid'
            self.assertEqual(c.post('/backtest',json=payload,headers={'x-api-key':'test-key'}).status_code,422)
