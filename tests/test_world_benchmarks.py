"""External benchmark reproduction. No changes to original model."""
import json,unittest,sys
from pathlib import Path
from datetime import datetime
from fractions import Fraction as F
from math import floor
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from lagadha import event
def delta(x,y):
    return F(int((datetime.fromisoformat(x.replace('Z','+00:00'))-datetime.fromisoformat(y.replace('Z','+00:00'))).total_seconds()),86400)
class WorldBenchmarkTests(unittest.TestCase):
    def test_all_phase_cases(self):
        x=json.loads((root/'docs/data/world_use_cases.json').read_text())
        period=event('month',1); self.assertEqual(period,F(915,31))
        self.assertEqual(len(x['phase_results']),14)
        for r in x['phase_results']:
            d=delta(r['phase_time'],x['phase_anchor'])
            offset=F(0) if r['phase']=='new' else F(1,2)
            k=floor(d/F('29.530588')-offset+F(1,2))+offset
            self.assertEqual(k,r['cycle_index'])
            err=k*period-d
            self.assertAlmostEqual(float(err),r['signed_error_days'],places=8)
            self.assertEqual(abs(err)<=F(61,62),r['within_one_tithi'])
            self.assertEqual(floor((d/period*30)%30)+1,r['model_tithi'])
    def test_seasons_and_apollo(self):
        x=json.loads((root/'docs/data/world_use_cases.json').read_text())
        for r in x['season_results']:
            d=delta(r['time'],x['season_anchor'])
            q=F(r['quarter'],4)
            k=floor(d/366-q+F(1,2))+q
            self.assertAlmostEqual(float(366*k-d),r['error_days'],places=8)
        a=x['apollo']; d=delta(a['time'],a['new_moon'])
        self.assertEqual(floor(d*62/61)%30+1,a['local_tithi_30'])
        self.assertTrue(delta(a['first_quarter'],a['time'])>0)
