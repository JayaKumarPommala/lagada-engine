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

    def test_bidirectional_and_season_decomposition(self):
        x=json.loads((root/'docs/data/world_use_cases.json').read_text())
        a=x['apollo']
        rate=360/event('month',1)
        self.assertEqual(rate,F(744,61))
        for r in a['phase_anchors']:
            e=(F(r['phase_deg'])+delta(a['time'],r['time'])*rate)%360
            self.assertAlmostEqual(float(e),r['elongation_deg'],places=8)
            self.assertEqual(floor(e/12)+1,r['tithi_30'])
        self.assertEqual([r['tithi_30'] for r in a['phase_anchors']],[8,7,6,7,7])
        nearest=min(a['phase_anchors'],key=lambda r:abs(delta(a['time'],r['time'])))
        self.assertEqual(nearest['label'],'Next first quarter')
        s=x['season_audit']
        drift=3*366-delta(s['local_anchor'],x['season_anchor'])
        actual=delta(x['season_results'][-1]['time'],s['local_anchor'])
        self.assertAlmostEqual(float(drift),s['prior_drift_days'],places=8)
        prev=s['local_anchor']
        for i,(r,v) in enumerate(zip(s['rows'],x['season_results']),1):
            elapsed=delta(v['time'],s['local_anchor'])
            self.assertAlmostEqual(float(delta(v['time'],prev)),r['actual_quarter_length_days'],places=8)
            local=F(366*i,4)-elapsed
            yr=(366-actual)*i/4
            unequal=actual*i/4-elapsed
            self.assertEqual(local,yr+unequal)
            self.assertAlmostEqual(float(drift+local),v['error_days'],places=8)
            prev=v['time']
