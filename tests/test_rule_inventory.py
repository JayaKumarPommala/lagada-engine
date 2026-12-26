import json,unittest,sys
from pathlib import Path
from fractions import Fraction as F
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from lagadha import event
class RuleInventoryTests(unittest.TestCase):
    def test_all_printed_units_and_verses(self):
        data=json.loads((root/'docs/data/rule_inventory.json').read_text())
        corpus=json.loads((root/'docs/data/verse_corpus.json').read_text())['records']
        self.assertEqual([r['number'] for r in data['text_units']],list(range(1,41)))
        ids={r['id'] for r in corpus}
        self.assertEqual({v for r in data['text_units'] for v in r['verses']},ids)
        self.assertEqual(len(ids),81)
        self.assertEqual(data['counts']['computational_verse_records'],sum(r['rule'] not in ('context','variant','excluded','deities','classification') for r in corpus))
    def test_drift_exact_fraction_reference(self):
        x=json.loads((root/'docs/data/drift_audit.json').read_text())
        ref={k:F(v) for k,v in x['modern'].items()}
        for r in x['rows']:
            n=r['yugas']; d=event('yuga',n)
            self.assertEqual(d,r['days'])
            for key,period,count in [('tropical','tropical_year',5),('sidereal_solar','sidereal_year',5),('synodic','synodic_month',62),('sidereal_lunar','sidereal_month',67)]:
                e=d-n*count*ref[period]
                self.assertAlmostEqual(float(e),r[key],places=8)
            self.assertAlmostEqual(float(d+n-5*n*ref['tropical_year']),r['plus_day_tropical'],places=8)
            self.assertAlmostEqual(float(d+n-62*n*ref['synodic_month']),r['plus_day_synodic'],places=8)
