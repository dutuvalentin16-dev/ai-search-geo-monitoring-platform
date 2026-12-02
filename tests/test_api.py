import unittest
from fastapi.testclient import TestClient
from geo.api import app
class ApiTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.c=TestClient(app)
 def test_health(self):self.assertEqual(self.c.get('/health').json()['mode'],'synthetic demo')
 def test_visibility(self):self.assertEqual(len(self.c.get('/v1/visibility').json()),4)
 def test_engine_scope(self):self.assertEqual(self.c.get('/v1/visibility?engine=Gemini').json()[0]['scheduled'],720)
 def test_gsc(self):self.assertEqual(len(self.c.get('/v1/gsc?surface=search_ai&dimension=page').json()['rows']),8)
 def test_device_grain(self):self.assertEqual(len(self.c.get('/v1/gsc?dimension=device').json()['rows']),3)
 def test_discover_device_rejected(self):self.assertEqual(self.c.get('/v1/gsc?surface=discover_ai&dimension=device').status_code,422)
 def test_invalid_grain(self):self.assertEqual(self.c.get('/v1/gsc?dimension=prompt').status_code,422)
 def test_observations(self):self.assertEqual(len(self.c.get('/v1/observations?limit=7').json()['items']),7)
 def test_limit(self):self.assertEqual(self.c.get('/v1/observations?limit=1000').status_code,422)
 def test_groups(self):self.assertEqual(len(self.c.get('/v1/query-groups').json()),4)
 def test_referrals(self):self.assertEqual(len(self.c.get('/v1/referrals').json()),90)
 def test_read_only(self):self.assertEqual(self.c.post('/v1/observations',json={}).status_code,405)
