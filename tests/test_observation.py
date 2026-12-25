import sys,json,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from lagadha_observation import assess
class EvidenceTests(unittest.TestCase):
    def test_real_published_calculations(self):
        rows=json.loads((root/'docs/data/observation_benchmarks.json').read_text())['records']
        self.assertEqual(assess(rows[0],10)['delay_minutes'],3)
        self.assertEqual(assess(rows[0],10)['result'],'fails_caturdashi')
        self.assertEqual(assess(rows[1],10)['result'],'insufficient_evidence')
        self.assertFalse(assess(rows[0],10)['direct_observation'])
    def test_synthetic_boundary_cases(self):
        r=dict(type='synthetic_test',source='test fixture',place='test',sunrise='2025-01-01T07:00:00+05:30',moonrise='2025-01-01T07:03:00+05:30',tithi_at_sunrise=29,precision_minutes=1)
        self.assertEqual(assess(r)['result'],'after_sunrise_tolerance_unspecified')
        self.assertEqual(assess(r,4)['result'],'candidate_under_selected_tolerance')
        self.assertEqual(assess(r,3)['result'],'uncertain_at_selected_tolerance')
        self.assertFalse(assess(r,4)['historical_rule_confirmed'])
        self.assertEqual(assess(dict(r,moonrise='2025-01-01T06:55:00+05:30'),10)['result'],'moon_before_sunrise')
        with self.assertRaises(ValueError): assess(dict(r,moonrise='2025-01-01T07:03:00'),10)
    def test_apparatus_index(self):
        d=json.loads((root/'docs/data/apparatus_index.json').read_text(encoding='utf-8'))
        self.assertEqual(d['pada_loci'],len(d['loci']))
        self.assertEqual(len({(x['verse'],x['pada']) for x in d['loci']}),len(d['loci']))
        self.assertEqual(d['verse_entries'],len({x['verse'] for x in d['loci']}))
        self.assertTrue(all(x['printed_page'] in (26,27,31,32) for x in d['loci']))

    def test_variant_discriminator(self):
        from lagadha_rules import bhamsa,bhadanakala
        rows=json.loads((root/'docs/data/variant_numeric_audit.json').read_text())['rows']
        self.assertEqual(len(rows),124)
        matches={72:0,73:0}
        for x in rows:
            p=x['P']; q,r=divmod(bhamsa(p)[1],8)
            exact=bhadanakala(p)['exact_kala']
            self.assertEqual(x['exact'],exact)
            for k in (72,73):
                value=(19*q-k*r)%603
                self.assertEqual(x[f'reading_{k}'],value)
                matches[k]+=value==exact
        self.assertEqual(matches,{72:16,73:124})
