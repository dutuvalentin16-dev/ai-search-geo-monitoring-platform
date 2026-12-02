import copy,csv,json,tempfile,unittest
from pathlib import Path
from geo.pipeline import BRANDS,OWN,canonical,generate,build,validate,metrics,mentions,host,normalize_gsc,render,ratio
from geo.import_observations import summarize

class PipelineTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=canonical();cls.raw=generate()
 def test_valid(self):self.assertTrue(validate(self.data))
 def test_determinism(self):self.assertEqual(self.data,canonical())
 def test_sample(self):self.assertEqual(len(self.data['observations']),3600)
 def test_failed(self):self.assertLess(self.data['baseline']['successful'],3600)
 def test_prompt_count(self):self.assertEqual(len(self.data['prompts']),12)
 def test_all_engines(self):self.assertEqual(len({r['engine'] for r in self.data['observations']}),5)
 def test_mentions_reconcile(self):self.assertEqual(sum(len(mentions(r['text'])) for r in self.raw['runs']),self.data['baseline']['mentions'])
 def test_citations_reconcile(self):self.assertEqual(sum(len(set(r['citations'])) for r in self.raw['runs']),self.data['baseline']['citations'])
 def test_visibility(self):self.assertAlmostEqual(metrics(self.data['observations'],BRANDS[0])['visibility'],1888/3507)
 def test_share_voice(self):self.assertAlmostEqual(sum(metrics(self.data['observations'],b)['share_of_voice'] for b in BRANDS),1)
 def test_failed_denominator(self):self.assertEqual(metrics([{'status':'failed','mentions':[],'citations':[]}],BRANDS[0])['visibility'],None)
 def test_no_brand_double_count(self):self.assertEqual(mentions('Aster Workspace then ASTER WORKSPACE'),[BRANDS[0]])
 def test_order(self):self.assertEqual(mentions('Cobalt Desk and Aster Workspace'),[BRANDS[1],BRANDS[0]])
 def test_boundary(self):self.assertEqual(mentions('Aster Workspaces'),[])
 def test_host_exact(self):self.assertNotEqual(host('https://aster.example.test.other.test/x'),OWN)
 def test_invalid_host(self):self.assertRaises(ValueError,host,'javascript:alert(1)')
 def test_url_credentials(self):self.assertRaises(ValueError,host,'https://u:p@example.test/x')
 def test_ratio_missing(self):self.assertIsNone(ratio(0,0))
 def test_tamper_counts(self):
  d=copy.deepcopy(self.data);d['baseline']['mentions']+=1;self.assertRaises(ValueError,validate,d)
 def test_duplicate_run(self):
  d=copy.deepcopy(self.data);d['observations'].append(d['observations'][0]);self.assertRaises(ValueError,validate,d)
 def test_tamper_gsc(self):
  d=copy.deepcopy(self.data);d['gsc']['search_ai']['date'][0]['clicks']=999999;self.assertRaises(ValueError,validate,d)
 def test_wrong_band(self):
  d=copy.deepcopy(self.data);d['groups'][0]['share_band']='42%';self.assertRaises(ValueError,validate,d)
 def test_tamper_referral(self):
  d=copy.deepcopy(self.data);d['referrals'][0]['conversions']=999999;self.assertRaises(ValueError,validate,d)
 def test_public_boundary(self):
  d=copy.deepcopy(self.data);d['meta']['own_brand']='changed'
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'output';self.assertRaises(ValueError,render,d,p);self.assertFalse(p.exists())
 def test_render(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);render(self.data,p);self.assertEqual(json.loads((p/'snapshot.json').read_text()),self.data);self.assertIn('synthetic demo',(p/'index.html').read_text())
 def test_fixture_country_and_device_totals(self):
  for tables in self.data['gsc'].values():
   for dimension in ('country','device'):
    if dimension not in tables:continue
    for key in ('clicks','impressions'):self.assertEqual(sum(r[key] for r in tables[dimension]),sum(r[key] for r in tables['date']))
 def test_gsc_margins_separate(self):self.assertNotEqual(sum(r['impressions'] for r in self.data['gsc']['search_ai']['date']),sum(r['impressions'] for r in self.data['gsc']['search_ai']['page']))

class ImportTests(unittest.TestCase):
 def test_weighted_ctr(self):
  rows=normalize_gsc('Date,Clicks,Impressions,CTR\n2026-11-01,10,100,10%\n2026-11-02,1,1,100%\n','date');self.assertAlmostEqual(sum(r['clicks'] for r in rows)/sum(r['impressions'] for r in rows),11/101)
 def test_missing_is_not_zero(self):self.assertRaises(ValueError,normalize_gsc,'Date,Clicks,Impressions\n2026-11-01,-,10\n','date')
 def test_zero_impressions(self):self.assertIsNone(normalize_gsc('Date,Clicks,Impressions\n2026-11-01,0,0\n','date')[0]['ctr'])
 def test_duplicate_dimension(self):self.assertRaises(ValueError,normalize_gsc,'Date,Clicks,Impressions\n2026-11-01,1,10\n2026-11-01,2,10\n','date')
 def test_page(self):self.assertEqual(normalize_gsc('Top pages,Clicks,Impressions\nhttps://example.test/a,3,20\n','page')[0]['clicks'],3)
 def test_missing_headers(self):self.assertRaises(ValueError,normalize_gsc,'Date,Views\n2026-11-01,10\n','date')
 def test_private_labels(self):
  rows=[{'id':'r','engine':'Imported','status':'ok','text':'Alpha Beta then Alpha','citations':['https://example.test/a','https://example.test/a'],'sentiment':{'Alpha':'positive'}}]
  d=summarize(rows,['Alpha','Beta'],'example.test');self.assertEqual(d['brands'][0]['sentiment_labels'],{'positive':1});self.assertEqual(d['brands'][1]['sentiment_labels'],{'unclassified':1});self.assertEqual(d['own_citation_rate'],1);self.assertEqual(len(d['observations'][0]['citations']),1)
 def test_failed_import(self):
  d=summarize([{'id':'f','engine':'Imported','status':'failed','text':'','citations':[]}],['Alpha'],'example.test');self.assertIsNone(d['brands'][0]['visibility'])
 def test_label_without_mention(self):self.assertRaises(ValueError,summarize,[{'id':'r','engine':'Imported','status':'ok','text':'Beta','citations':[],'sentiment':{'Alpha':'positive'}}],['Alpha','Beta'],'example.test')
